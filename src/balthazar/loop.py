"""Main agent loop - coordinates telnet I/O, parsing, and LLM decisions."""

import asyncio
import logging
import time
from pathlib import Path

from balthazar.agent.llm import LLMAgent
from balthazar.agent.memory import AgentMemory
from balthazar.agent.skills import (
    format_knowledge_for_prompt,
    format_skills_for_prompt,
    load_knowledge,
    load_skills,
)
from balthazar.config import Config
from balthazar.game.commands import validate_command
from balthazar.game.state import CombatState, GameState
from balthazar.parser.ansi import strip_ansi
from balthazar.parser.output import detect_cant_go, detect_death
from balthazar.parser.state import StateExtractor
from balthazar.telnet.client import MudClient

logger = logging.getLogger(__name__)


class AgentLoop:
    def __init__(self, config: Config):
        self.config = config
        self.mud = MudClient(config.mud)
        self.llm = LLMAgent(config.llm)
        self.extractor = StateExtractor()
        self.state = GameState()
        self.memory = AgentMemory()
        self._running = False
        self._turn = 0
        self._session_log: list[str] = []

    async def setup(self) -> None:
        logger.info("Loading skills from %s", self.config.bot.skills_dir)
        skills = load_skills(self.config.bot.skills_dir)
        skills_text = format_skills_for_prompt(skills)

        logger.info("Loading knowledge from %s", self.config.bot.knowledge_dir)
        knowledge = load_knowledge(self.config.bot.knowledge_dir)
        knowledge_text = format_knowledge_for_prompt(knowledge)

        self.llm.set_system_additions(skills_text, knowledge_text)
        self.llm.reset_conversation()

    async def run(self) -> None:
        logger.info("=== Balthazar Agent starting ===")
        await self.setup()

        connected = await self.mud.login()
        if not connected:
            logger.error("Failed to log in to MUD")
            return

        await asyncio.sleep(1.0)
        initial_output = await self.mud.read_until_prompt(timeout=15.0)
        if initial_output:
            self.state = self.extractor.update(initial_output, self.state)
            self._log_turn("(initial)", initial_output)
            self.memory.record(0, "(login)", initial_output[:300], self.state.room.name)

        self._running = True
        self._turn = 1

        while self._running and self._turn <= self.config.bot.max_turns:
            if self.state.combat == CombatState.DEAD:
                logger.warning("Character died at turn %d", self._turn)
                self.memory.record_death()
                await asyncio.sleep(2.0)
                try:
                    await self.mud.read_until_prompt(timeout=10.0)
                except Exception:
                    pass
                self.state.combat = CombatState.IDLE

            state_text = self._format_state_for_llm()
            history = self.memory.get_recent_history(10)
            memory_context = self.memory.get_context_for_prompt()

            decision = await self.llm.decide(state_text, history, memory_context)
            command = decision.get("command", "look").strip()
            reasoning = decision.get("reasoning", "")

            if decision.get("flag_bug"):
                logger.warning("BUG FLAGGED: %s", decision.get("bug_note", reasoning))

            if not validate_command(command):
                logger.warning("Invalid command rejected: %s", command)
                command = "look"

            logger.info("Turn %d: [%s] - %s", self._turn, command, reasoning[:120])

            await self.mud.send_command(command)
            self.state.last_command = command

            await asyncio.sleep(self.config.bot.command_cooldown_ms / 1000.0)

            output = await self.mud.read_until_prompt(timeout=30.0)
            if not output:
                logger.warning("No response at turn %d, retrying with look", self._turn)
                await self.mud.send_command("look")
                await asyncio.sleep(1.0)
                output = await self.mud.read_until_prompt(timeout=10.0)
                if not output:
                    logger.error("MUD appears unresponsive at turn %d", self._turn)
                    break

            self.state = self.extractor.update(output, self.state)
            self._log_turn(command, output)

            if detect_cant_go(strip_ansi(output)):
                logger.debug("Movement blocked: %s", command)

            self.memory.record(
                self._turn,
                command,
                strip_ansi(output)[:300],
                self.state.room.name,
            )

            if detect_death(strip_ansi(output)):
                self.memory.record_death()

            self._turn += 1

            if self._turn % 50 == 0:
                self._compact_history()

        logger.info("=== Agent loop ended at turn %d ===", self._turn)

    def stop(self) -> None:
        self._running = False

    async def shutdown(self) -> None:
        self._running = False
        await self.llm.close()
        await self.mud.disconnect()
        self._save_session_log()

    def _format_state_for_llm(self) -> str:
        c = self.state.character
        r = self.state.room
        return (
            f"Room: {r.name or 'Unknown'}\n"
            f"Exits: {', '.join(r.exits) if r.exits else 'unknown'}\n"
            f"HP: {c.hp}/{c.hp_max} | Mana: {c.mana}/{c.mana_max} | MV: {c.moves}\n"
            f"Level: {c.level} | Combat: {self.state.combat.value}\n"
            f"Mobs: {', '.join(r.mobs) if r.mobs else 'none'}\n"
            f"Items: {', '.join(r.items) if r.items else 'none visible'}\n"
            f"Players: {', '.join(r.players) if r.players else 'none'}\n"
            f"Last command: {self.state.last_command or '(none)'}\n"
        )

    def _compact_history(self) -> None:
        summary = (
            f"At turn {self._turn}: "
            f"room={self.state.room.name}, "
            f"HP={self.state.character.hp}/{self.state.character.hp_max}, "
            f"combat={self.state.combat.value}"
        )
        self.memory.set_summary(summary)

    def _log_turn(self, command: str, output: str) -> None:
        entry = (
            f"\n{'='*60}\n"
            f"TURN {self._turn} | CMD: {command}\n"
            f"{'='*60}\n"
            f"{strip_ansi(output)}\n"
        )
        self._session_log.append(entry)

    def _save_session_log(self) -> None:
        log_dir = self.config.bot.log_dir
        log_dir.mkdir(parents=True, exist_ok=True)
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        logfile = log_dir / f"session_{timestamp}.log"
        logfile.write_text("\n".join(self._session_log), encoding="utf-8")
        logger.info("Session log saved to %s", logfile)
