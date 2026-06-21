"""LLM agent layer - DeepSeek API integration with structured output."""

import json
import logging
import re

import httpx

from balthazar.config import LLMConfig

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are Balthazar, an expert MajorMUD player and playtesting bot.
You are connected to a MajorMUD telnet server and must play the game autonomously.

## Core Rules
1. Respond with exactly ONE game command per turn.
2. Your response MUST be valid JSON: {"command": "<command>", "reasoning": "<why>", "flag_bug": false, "bug_note": null}
3. Never output anything except the JSON object.
4. Use lowercase commands (north, south, kill goblin, cast harm on orc, etc.).
5. Wait for the prompt (>) before issuing the next command.

## Command Reference
- Movement: north/n, south/s, east/e, west/w, up/u, down/d, ne, nw, se, sw
- Combat: kill <target>, attack <target>, bash, backstab, break (stop combat)
- Interaction: look/l, get <item>, drop <item>, open <dir>, close <dir>
- Shopping: list, buy <item>, sell <item>
- Inventory: i, eq, wear <item>, remove <item>
- Spells: cast <spell> on <target>, spells/sp, powers/pow
- Social: say <msg>, greet <npc>, ask <npc> <topic>
- Utility: rest, health/hea, stats/st, experience/exp, who, map, help
- Party: invite <player>, join, leave, follow
- Stealth: hide, sneak, search <dir>

## Decision Priority
1. If HP < 30%, REST or FLEE to safety.
2. If in combat, continue attacking or cast combat spells until enemy dead.
3. If room has items on ground, GET them.
4. If room has hostile mobs, KILL them (if strong enough).
5. If room has friendly NPCs, GREET and ASK them.
6. Explore unmapped exits.
7. Follow quest objectives.
"""


class LLMAgent:
    def __init__(self, config: LLMConfig):
        self.config = config
        self._client = httpx.AsyncClient(
            base_url=config.base_url,
            headers={
                "Authorization": f"Bearer {config.api_key}",
                "Content-Type": "application/json",
            },
            timeout=30.0,
        )
        self._system_prompt = SYSTEM_PROMPT
        self._conversation: list[dict] = []

    def set_system_additions(self, skills_text: str, knowledge_text: str) -> None:
        additions = []
        if skills_text:
            additions.append(skills_text)
        if knowledge_text:
            additions.append(knowledge_text)
        if additions:
            self._system_prompt = SYSTEM_PROMPT + "\n\n" + "\n\n".join(additions)

    def reset_conversation(self) -> None:
        self._conversation = []

    async def decide(self, state_text: str, history: str, memory_context: str) -> dict:
        user_message = f"""## Current State
{state_text}

## Memory
{memory_context}

## Recent History
{history}

Respond with exactly one JSON object containing your next command."""

        messages = [
            {"role": "system", "content": self._system_prompt},
            *self._conversation[-6:],
            {"role": "user", "content": user_message},
        ]

        try:
            response = await self._client.post(
                "/chat/completions",
                json={
                    "model": self.config.model,
                    "messages": messages,
                    "temperature": self.config.temperature,
                    "max_tokens": self.config.max_tokens,
                    "response_format": {"type": "json_object"},
                },
            )
            response.raise_for_status()
            data = response.json()
            content = data["choices"][0]["message"]["content"]
            result = self._parse_response(content)

            self._conversation.append({"role": "user", "content": user_message})
            self._conversation.append({"role": "assistant", "content": json.dumps(result)})

            if len(self._conversation) > 20:
                self._conversation = self._conversation[-10:]

            return result

        except httpx.HTTPStatusError as e:
            logger.error("LLM API error: %s - %s", e.response.status_code, e.response.text[:500])
            return self._fallback_response(f"API error {e.response.status_code}")
        except (httpx.RequestError, json.JSONDecodeError) as e:
            logger.error("LLM request error: %s", e)
            return self._fallback_response(str(e))

    def _parse_response(self, content: str) -> dict:
        try:
            result = json.loads(content)
        except json.JSONDecodeError:
            json_match = re.search(r"\{.*\}", content, re.DOTALL)
            if json_match:
                try:
                    result = json.loads(json_match.group())
                except json.JSONDecodeError:
                    return self._fallback_response("Failed to parse LLM response")
            else:
                cmd = content.strip().split("\n")[0].strip().strip('"')
                return {"command": cmd, "reasoning": "Fallback extraction", "flag_bug": False, "bug_note": None}

        return {
            "command": result.get("command", "look"),
            "reasoning": result.get("reasoning", ""),
            "flag_bug": result.get("flag_bug", False),
            "bug_note": result.get("bug_note"),
        }

    def _fallback_response(self, reason: str) -> dict:
        return {
            "command": "look",
            "reasoning": f"Fallback: {reason}",
            "flag_bug": False,
            "bug_note": None,
        }

    async def close(self) -> None:
        await self._client.aclose()
