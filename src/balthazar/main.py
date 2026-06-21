"""Balthazar - LLM-powered MajorMUD playtest bot entry point."""

import asyncio
import logging
import signal
import sys

from balthazar.config import get_config
from balthazar.loop import AgentLoop

logger = logging.getLogger("balthazar")


def setup_logging(level: str) -> None:
    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.INFO),
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        stream=sys.stdout,
    )
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("telnetlib3").setLevel(logging.WARNING)


async def main() -> None:
    config = get_config()
    setup_logging(config.bot.log_level)

    if not config.llm.api_key:
        logger.error("DEEPSEEK_API_KEY not set. Create a .env file or set the environment variable.")
        sys.exit(1)

    if not config.mud.host:
        logger.error("MUD_HOST not set. Create a .env file or set the environment variable.")
        sys.exit(1)

    logger.info("Starting Balthazar v%s", __import__("balthazar").__version__)
    logger.info("MUD: %s:%d", config.mud.host, config.mud.port)
    logger.info("LLM: %s @ %s", config.llm.model, config.llm.base_url)

    loop = AgentLoop(config)

    def shutdown_handler(sig, frame):
        logger.info("Received signal %s, shutting down", sig)
        loop.stop()

    signal.signal(signal.SIGINT, shutdown_handler)
    signal.signal(signal.SIGTERM, shutdown_handler)

    try:
        await loop.run()
    except Exception:
        logger.exception("Fatal error in agent loop")
    finally:
        await loop.shutdown()


if __name__ == "__main__":
    asyncio.run(main())
