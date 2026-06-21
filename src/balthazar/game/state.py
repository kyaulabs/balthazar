"""Game state dataclasses for MajorMUD."""

from dataclasses import dataclass, field
from enum import Enum


class CombatState(str, Enum):
    IDLE = "idle"
    ENGAGED = "engaged"
    DEAD = "dead"


class Encumbrance(str, Enum):
    NONE = "none"
    LIGHT = "light"
    MEDIUM = "medium"
    HEAVY = "heavy"


@dataclass
class CharacterStats:
    hp: int = 100
    hp_max: int = 100
    mana: int = 100
    mana_max: int = 100
    moves: int = 100
    moves_max: int = 100
    level: int = 1
    experience: str = "0%"
    alignment: str = "neutral"
    encumbrance: Encumbrance = Encumbrance.NONE
    status_effects: list[str] = field(default_factory=list)


@dataclass
class Room:
    name: str = ""
    description: str = ""
    exits: list[str] = field(default_factory=list)
    mobs: list[str] = field(default_factory=list)
    items: list[str] = field(default_factory=list)
    players: list[str] = field(default_factory=list)


@dataclass
class Inventory:
    worn: list[str] = field(default_factory=list)
    carried: list[str] = field(default_factory=list)
    keys: list[str] = field(default_factory=list)
    wealth_copper: int = 0


@dataclass
class CombatEvent:
    attacker: str = ""
    target: str = ""
    damage: int = 0
    message: str = ""
    is_critical: bool = False
    is_killing_blow: bool = False


@dataclass
class GameState:
    character: CharacterStats = field(default_factory=CharacterStats)
    room: Room = field(default_factory=Room)
    inventory: Inventory = field(default_factory=Inventory)
    combat: CombatState = CombatState.IDLE
    last_combat_events: list[CombatEvent] = field(default_factory=list)
    last_command: str = ""
    last_raw_output: str = ""
    turn_count: int = 0
