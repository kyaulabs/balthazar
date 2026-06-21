"""ANSI escape code stripping and basic terminal emulation helpers."""

import re

ANSI_ESCAPE = re.compile(r"\x1b\[[0-9;]*[a-zA-Z]")
ANSI_CSI = re.compile(r"\x1b\[[0-9;]*[mKJHsufABCD]")


def strip_ansi(text: str) -> str:
    """Strip all ANSI escape sequences from text."""
    return ANSI_ESCAPE.sub("", text)


def strip_csi(text: str) -> str:
    """Strip only CSI (Control Sequence Introducer) sequences."""
    return ANSI_CSI.sub("", text)


def has_ansi(text: str) -> bool:
    """Check if text contains ANSI escape sequences."""
    return bool(ANSI_ESCAPE.search(text))


def split_ansi_blocks(text: str) -> list[str]:
    """Split text at ANSI clear-screen or cursor-home sequences."""
    return re.split(r"\x1b\[2J|\x1b\[H", text)
