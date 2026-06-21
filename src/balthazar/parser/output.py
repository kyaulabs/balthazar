"""Output buffering and prompt detection for MajorMUD text."""

import re
import logging

logger = logging.getLogger(__name__)

PROMPT_RE = re.compile(r">\s*$")
STATLINE_RE = re.compile(
    r"HP:\s*(?P<hp>\d+)/(?P<hp_max>\d+)\s+"
    r"(?:MA|KAI|MN):\s*(?P<mana>\d+)/(?P<mana_max>\d+)\s+"
    r"MV:\s*(?P<moves>\d+)",
    re.IGNORECASE,
)
COMBAT_HIT_RE = re.compile(
    r"(?:You|The\s+\w+)\s+(?:hit|slash|bash|strike|pierce|smash|wound|graze|"
    r"miss)\s+(?:the\s+)?(?:\w+\s+)*?(?:for\s+)?(?P<damage>\d+)?",
    re.IGNORECASE,
)
COMBAT_ENGAGED_RE = re.compile(
    r"(?:You are now in combat|attacks? you|You are attacked|combat engaged)",
    re.IGNORECASE,
)
COMBAT_END_RE = re.compile(
    r"(?:You have slain|is dead|combat ends|You are no longer in combat)",
    re.IGNORECASE,
)
EXITS_RE = re.compile(r"(?:Obvious\s+)?[Ee]xits?:\s*(.+)", re.IGNORECASE)
ALSO_HERE_RE = re.compile(r"Also here:\s*(.+)", re.IGNORECASE)
ROOM_NAME_RE = re.compile(r"^\[?([A-Za-z][A-Za-z\s',\-]+)\]?$", re.MULTILINE)
DEATH_RE = re.compile(r"You have died|You are dead|falls? to the ground.*dead", re.IGNORECASE)
REST_RE = re.compile(r"You begin resting|You are already resting|You stop resting", re.IGNORECASE)
CANT_GO_RE = re.compile(r"You can't go that way|The way is blocked|Not while you're fighting", re.IGNORECASE)
EXPERIENCE_RE = re.compile(r"Experience:\s*(.+)", re.IGNORECASE)


def detect_prompt(text: str) -> bool:
    """Check if text ends with a game prompt."""
    lines = text.strip().split("\n")
    if not lines:
        return False
    last_line = lines[-1].strip()
    return bool(PROMPT_RE.search(last_line))


def extract_statline(text: str) -> dict | None:
    """Extract HP/MA/MV from a statline if present."""
    match = STATLINE_RE.search(text)
    if not match:
        return None
    return {
        "hp": int(match.group("hp")),
        "hp_max": int(match.group("hp_max")),
        "mana": int(match.group("mana")),
        "mana_max": int(match.group("mana_max")),
        "moves": int(match.group("moves")),
    }


def extract_exits(text: str) -> list[str]:
    """Extract exit directions from text."""
    match = EXITS_RE.search(text)
    if not match:
        return []
    exits_str = match.group(1).strip()
    return [e.strip().lower() for e in re.split(r"[,;]\s*", exits_str) if e.strip()]


def extract_mobs(text: str) -> list[str]:
    """Extract mob/player names from 'Also here:' lines."""
    match = ALSO_HERE_RE.search(text)
    if not match:
        return []
    return [m.strip() for m in re.split(r"[,;]\s*", match.group(1).strip()) if m.strip()]


def detect_combat_engaged(text: str) -> bool:
    """Check if combat has been initiated in this output."""
    return bool(COMBAT_ENGAGED_RE.search(text))


def detect_combat_end(text: str) -> bool:
    """Check if combat has ended in this output."""
    return bool(COMBAT_END_RE.search(text))


def detect_death(text: str) -> bool:
    """Check if character died in this output."""
    return bool(DEATH_RE.search(text))


def detect_cant_go(text: str) -> bool:
    """Check if movement was blocked."""
    return bool(CANT_GO_RE.search(text))


def is_resting(text: str) -> bool:
    """Check if resting-related messages are present."""
    return bool(REST_RE.search(text))


def extract_experience(text: str) -> str:
    """Extract experience percentage."""
    match = EXPERIENCE_RE.search(text)
    if match:
        return match.group(1).strip()
    return "unknown"


def clean_output(text: str) -> str:
    """Clean MUD output into readable text blocks."""
    lines = text.split("\n")
    cleaned = []
    for line in lines:
        stripped = line.strip()
        if stripped:
            cleaned.append(stripped)
    return "\n".join(cleaned)


def chunk_by_blocks(text: str) -> list[str]:
    """Split output into logical blocks separated by blank lines or ---."""
    return re.split(r"\n\s*\n|---+", text)
