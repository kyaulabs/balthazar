"""Memory management for agent short-term and long-term context."""

from dataclasses import dataclass, field
from datetime import datetime, timezone


@dataclass
class MemoryEntry:
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    turn: int = 0
    command: str = ""
    observation: str = ""
    room: str = ""
    summary: str = ""


class AgentMemory:
    def __init__(self, max_short_term: int = 20, max_long_term: int = 200):
        self._short_term: list[MemoryEntry] = []
        self._long_term: list[str] = []
        self._max_short_term = max_short_term
        self._max_long_term = max_long_term
        self._summary = ""
        self._visited_rooms: set[str] = set()
        self._total_kills: int = 0
        self._total_deaths: int = 0
        self._items_collected: list[str] = []

    def record(self, turn: int, command: str, observation: str, room: str) -> None:
        entry = MemoryEntry(
            turn=turn,
            command=command,
            observation=observation,
            room=room,
            summary=f"Turn {turn}: {command} -> {observation[:200]}",
        )
        self._short_term.append(entry)
        if len(self._short_term) > self._max_short_term:
            old = self._short_term.pop(0)
            self._long_term.append(old.summary)
            if len(self._long_term) > self._max_long_term:
                self._long_term.pop(0)

        if room:
            self._visited_rooms.add(room)

    def record_kill(self) -> None:
        self._total_kills += 1

    def record_death(self) -> None:
        self._total_deaths += 1

    def record_item(self, item: str) -> None:
        if item not in self._items_collected:
            self._items_collected.append(item)

    def set_summary(self, summary: str) -> None:
        self._summary = summary

    def get_recent_history(self, n: int = 10) -> str:
        entries = self._short_term[-n:]
        if not entries:
            return "(No recent history)"
        lines = []
        for e in entries:
            lines.append(f"Turn {e.turn}: CMD=[{e.command}] ROOM=[{e.room}] -> {e.observation[:300]}")
        return "\n".join(lines)

    def get_context_for_prompt(self) -> str:
        parts = []
        parts.append(f"Sessions stats: {len(self._visited_rooms)} rooms visited, "
                     f"{self._total_kills} kills, {self._total_deaths} deaths")
        parts.append(f"Items collected: {', '.join(self._items_collected[-20:]) or 'none'}")
        if self._summary:
            parts.append(f"Session summary: {self._summary}")
        return "\n".join(parts)
