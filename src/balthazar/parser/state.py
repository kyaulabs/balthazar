"""Extract structured game state from parsed MUD output."""

import logging

from balthazar.game.state import (
    CharacterStats,
    CombatState,
    Encumbrance,
    GameState,
    Inventory,
    Room,
)
from balthazar.parser import ansi, output

logger = logging.getLogger(__name__)


class StateExtractor:
    def __init__(self):
        self._previous_room_name = ""
        self._in_combat = False

    def update(self, raw_output: str, state: GameState) -> GameState:
        clean = ansi.strip_ansi(raw_output)
        state.last_raw_output = raw_output

        stats = output.extract_statline(clean)
        if stats:
            state.character.hp = stats["hp"]
            state.character.hp_max = stats["hp_max"]
            state.character.mana = stats["mana"]
            state.character.mana_max = stats["mana_max"]
            state.character.moves = stats["moves"]

        exits = output.extract_exits(clean)
        if exits:
            state.room.exits = exits

        mobs = output.extract_mobs(clean)
        if mobs:
            state.room.mobs = mobs

        room_name = self._guess_room_name(clean)
        if room_name:
            state.room.name = room_name
            self._previous_room_name = room_name

        if output.detect_combat_engaged(clean):
            state.combat = CombatState.ENGAGED
            self._in_combat = True

        if output.detect_combat_end(clean):
            state.combat = CombatState.IDLE
            self._in_combat = False

        if output.detect_death(clean):
            state.combat = CombatState.DEAD

        exp = output.extract_experience(clean)
        if exp != "unknown":
            state.character.experience = exp

        state.turn_count += 1
        return state

    def _guess_room_name(self, text: str) -> str:
        lines = text.strip().split("\n")
        candidates = []
        for i, line in enumerate(lines):
            stripped = line.strip()
            if not stripped:
                continue
            if (
                len(stripped) >= 3
                and len(stripped) <= 60
                and stripped[0].isupper()
                and not stripped.startswith(("HP:", "MA:", "MV:", "Exits:", "Also", "You"))
                and not any(
                    kw in stripped.lower()
                    for kw in ["experience", "inventory", "equipment", "spells"]
                )
            ):
                candidates.append(stripped)
        if candidates:
            return candidates[0]
        return self._previous_room_name
