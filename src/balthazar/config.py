"""Configuration management - loads .env and provides typed config."""

import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()


@dataclass
class LLMConfig:
    api_key: str = field(default_factory=lambda: os.getenv("DEEPSEEK_API_KEY", ""))
    base_url: str = field(
        default_factory=lambda: os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com/v1")
    )
    model: str = field(default_factory=lambda: os.getenv("DEEPSEEK_MODEL", "deepseek-chat"))
    temperature: float = 0.7
    max_tokens: int = 128


@dataclass
class MudConfig:
    host: str = field(default_factory=lambda: os.getenv("MUD_HOST", "localhost"))
    port: int = field(default_factory=lambda: int(os.getenv("MUD_PORT", "23")))
    username: str = field(default_factory=lambda: os.getenv("MUD_USERNAME", ""))
    password: str = field(default_factory=lambda: os.getenv("MUD_PASSWORD", ""))
    character: str = field(default_factory=lambda: os.getenv("MUD_CHARACTER", ""))


@dataclass
class BotConfig:
    log_level: str = field(default_factory=lambda: os.getenv("LOG_LEVEL", "INFO"))
    log_dir: Path = field(default_factory=lambda: Path(os.getenv("LOG_DIR", "./logs")))
    skills_dir: Path = field(default_factory=lambda: Path(os.getenv("SKILLS_DIR", "./skills")))
    knowledge_dir: Path = field(
        default_factory=lambda: Path(os.getenv("KNOWLEDGE_DIR", "./knowledge"))
    )
    max_turns: int = field(default_factory=lambda: int(os.getenv("MAX_TURNS", "1000")))
    command_cooldown_ms: int = field(
        default_factory=lambda: int(os.getenv("COMMAND_COOLDOWN_MS", "500"))
    )


@dataclass
class Config:
    llm: LLMConfig = field(default_factory=LLMConfig)
    mud: MudConfig = field(default_factory=MudConfig)
    bot: BotConfig = field(default_factory=BotConfig)


_config: Config | None = None


def get_config() -> Config:
    global _config
    if _config is None:
        _config = Config()
    return _config
