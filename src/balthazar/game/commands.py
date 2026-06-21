"""MajorMUD command reference and validation."""

from enum import Enum


class CommandCategory(str, Enum):
    MOVEMENT = "movement"
    COMBAT = "combat"
    INTERACTION = "interaction"
    INVENTORY = "inventory"
    SPELL = "spell"
    COMMUNICATION = "communication"
    UTILITY = "utility"


MOVEMENT_COMMANDS = {
    "north", "n", "south", "s", "east", "e", "west", "w",
    "northeast", "ne", "northwest", "nw", "southeast", "se", "southwest", "sw",
    "up", "u", "down", "d",
    "go", "enter", "exit", "climb", "jump",
}

COMBAT_COMMANDS = {
    "attack", "a", "kill", "k", "bash", "aa", "backstab", "bs",
    "punch", "pu", "kick", "ki", "jumpkick", "ju", "break", "br",
    "smash", "killblow",
}

INTERACTION_COMMANDS = {
    "look", "l", "greet", "ask", "buy", "sell", "list",
    "read", "open", "close", "pull", "push", "turn",
    "use", "give", "drop", "get", "take",
    "pick", "picklock", "search", "disarm",
    "sit", "stand", "rest", "touch", "move",
    "lock", "unlock", "bribe",
}

INVENTORY_COMMANDS = {
    "inventory", "i", "inv", "equipment", "eq",
    "wear", "equip", "wield", "arm", "ready",
    "remove", "unready", "unequip",
    "stash", "share", "wealth",
}

SPELL_COMMANDS = {
    "cast", "c", "spells", "sp", "powers", "pow",
    "invoke", "read", "learn",
}

COMMUNICATION_COMMANDS = {
    "say", "talk", "whisper", "tell", "broadcast", "br",
    "page", "telepath", "tp", "gossip", "auction",
    "party", "invite", "uninvite", "join", "leave",
    "follow", "disband",
}

UTILITY_COMMANDS = {
    "help", "?", "profile", "score", "status", "st",
    "health", "hea", "stats", "experience", "exp",
    "map", "brief", "verbose", "save", "quit",
    "who", "train", "suicide", "reroll",
    "eat", "drink", "light", "hide", "sneak",
    "set", "feedback",
    "borrow", "skiff",
    "frontrank", "midrank", "backrank",
    "keys", "bankbook", "deposit", "withdraw",
    "drag", "aid", "share",
    "topten",
}

ALL_COMMANDS: dict[str, CommandCategory] = {}
for cmd in MOVEMENT_COMMANDS:
    ALL_COMMANDS[cmd] = CommandCategory.MOVEMENT
for cmd in COMBAT_COMMANDS:
    ALL_COMMANDS[cmd] = CommandCategory.COMBAT
for cmd in INTERACTION_COMMANDS:
    ALL_COMMANDS[cmd] = CommandCategory.INTERACTION
for cmd in INVENTORY_COMMANDS:
    ALL_COMMANDS[cmd] = CommandCategory.INVENTORY
for cmd in SPELL_COMMANDS:
    ALL_COMMANDS[cmd] = CommandCategory.SPELL
for cmd in COMMUNICATION_COMMANDS:
    ALL_COMMANDS[cmd] = CommandCategory.COMMUNICATION
for cmd in UTILITY_COMMANDS:
    ALL_COMMANDS[cmd] = CommandCategory.UTILITY


def validate_command(command: str) -> bool:
    """Check if the base verb of a command is valid."""
    if not command or not command.strip():
        return False
    verb = command.strip().split()[0].lower()
    return verb in ALL_COMMANDS


def get_command_category(command: str) -> CommandCategory | None:
    """Get the category of a command's base verb."""
    if not command or not command.strip():
        return None
    verb = command.strip().split()[0].lower()
    return ALL_COMMANDS.get(verb)
