"""Telnet client for MajorMUD connection."""

import asyncio
import logging
import re
import time
from dataclasses import dataclass

import telnetlib3

from balthazar.config import MudConfig

logger = logging.getLogger(__name__)

PROMPT_PATTERN = re.compile(r">\s*$")
LOGIN_PROMPTS = [
    re.compile(r"enter your name|account|login|username", re.IGNORECASE),
    re.compile(r"password", re.IGNORECASE),
    re.compile(r"select|choose.*character", re.IGNORECASE),
    re.compile(r"enter the realm|press.*continue", re.IGNORECASE),
]


@dataclass
class LoginStep:
    pattern: re.Pattern
    response: str


class MudClient:
    def __init__(self, config: MudConfig):
        self.config = config
        self.reader: telnetlib3.TelnetReader | None = None
        self.writer: telnetlib3.TelnetWriter | None = None
        self._connected = False
        self._logged_in = False
        self._buffer = ""
        self._raw_transcript: list[str] = []

    async def connect(self) -> None:
        logger.info("Connecting to %s:%d", self.config.host, self.config.port)
        self.reader, self.writer = await telnetlib3.open_connection(
            self.config.host,
            self.config.port,
            term="xterm",
            encoding="utf-8",
        )
        self._connected = True
        await asyncio.sleep(0.5)

    async def login(self) -> bool:
        if not self._connected:
            await self.connect()

        login_steps = [
            LoginStep(LOGIN_PROMPTS[0], self.config.username + "\r\n"),
            LoginStep(LOGIN_PROMPTS[1], self.config.password + "\r\n"),
            LoginStep(LOGIN_PROMPTS[2], self.config.character + "\r\n"),
            LoginStep(LOGIN_PROMPTS[3], "\r\n"),
        ]

        for step in login_steps:
            output = await self._read_until(step.pattern, timeout=15)
            if output is None:
                logger.error("Login timed out waiting for: %s", step.pattern.pattern)
                return False
            self.writer.write(step.response)
            await self.writer.drain()
            await asyncio.sleep(0.3)

        await asyncio.sleep(1.0)
        post_login = await self._read_bytes(4096, timeout=3)
        if post_login:
            self._raw_transcript.append(post_login)

        self._logged_in = True
        logger.info("Login sequence complete")
        return True

    async def send_command(self, command: str) -> None:
        if not self._connected or not self.writer:
            logger.warning("Not connected, cannot send command")
            return
        self.writer.write(command + "\r\n")
        await self.writer.drain()
        logger.debug("Sent: %s", command)

    async def read_until_prompt(self, timeout: float = 30.0) -> str:
        output = await self._read_until(PROMPT_PATTERN, timeout)
        if output is None:
            return ""
        return output

    async def _read_until(self, pattern: re.Pattern, timeout: float = 30.0) -> str | None:
        start = time.monotonic()
        accumulated = self._buffer

        while time.monotonic() - start < timeout:
            if pattern.search(accumulated):
                self._buffer = ""
                self._raw_transcript.append(accumulated)
                return accumulated
            try:
                chunk = await asyncio.wait_for(
                    self.reader.read(4096),
                    timeout=1.0,
                )
            except asyncio.TimeoutError:
                continue
            if not chunk:
                await asyncio.sleep(0.1)
                continue
            accumulated += chunk

        logger.warning("Timed out waiting for pattern: %s", pattern.pattern)
        self._raw_transcript.append(accumulated)
        return accumulated or None

    async def _read_bytes(self, n: int, timeout: float = 5.0) -> str:
        try:
            data = await asyncio.wait_for(self.reader.read(n), timeout=timeout)
            return data or ""
        except asyncio.TimeoutError:
            return ""

    async def disconnect(self) -> None:
        if self.writer:
            self.writer.write("quit\r\n")
            await self.writer.drain()
            self.writer.close()
        self._connected = False
        self._logged_in = False
        logger.info("Disconnected from MUD")

    @property
    def is_connected(self) -> bool:
        return self._connected

    @property
    def is_logged_in(self) -> bool:
        return self._logged_in
