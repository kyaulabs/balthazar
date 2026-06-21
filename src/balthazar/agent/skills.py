"""Markdown skill loading and management for the agent."""

import logging
from dataclasses import dataclass, field
from pathlib import Path

logger = logging.getLogger(__name__)


@dataclass
class Skill:
    name: str
    content: str
    category: str = "general"
    priority: int = 0
    triggers: list[str] = field(default_factory=list)


def parse_skill_frontmatter(content: str) -> dict:
    """Parse YAML-like frontmatter from a skill markdown file."""
    meta: dict = {"category": "general", "priority": 0, "triggers": []}
    lines = content.split("\n")
    if lines and lines[0].strip() == "---":
        end = 0
        for i, line in enumerate(lines[1:], 1):
            if line.strip() == "---":
                end = i
                break
        for line in lines[1:end]:
            if ":" in line:
                key, _, value = line.partition(":")
                key = key.strip().lower()
                value = value.strip()
                if key == "category":
                    meta["category"] = value
                elif key == "priority":
                    try:
                        meta["priority"] = int(value)
                    except ValueError:
                        pass
                elif key == "triggers":
                    meta["triggers"] = [t.strip() for t in value.split(",") if t.strip()]
    return meta


def load_skill(filepath: Path) -> Skill | None:
    """Load a single skill from a markdown file."""
    try:
        raw = filepath.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as e:
        logger.warning("Failed to read skill file %s: %s", filepath, e)
        return None

    meta = parse_skill_frontmatter(raw)
    body_start = 0
    lines = raw.split("\n")
    if lines and lines[0].strip() == "---":
        for i, line in enumerate(lines[1:], 1):
            if line.strip() == "---":
                body_start = i + 1
                break

    body = "\n".join(lines[body_start:]).strip()
    name = filepath.stem.replace("-", " ").replace("_", " ").title()

    return Skill(
        name=name,
        content=body,
        category=meta.get("category", "general"),
        priority=meta.get("priority", 0),
        triggers=meta.get("triggers", []),
    )


def load_skills(skills_dir: Path) -> list[Skill]:
    """Load all .md skill files from a directory."""
    skills: list[Skill] = []
    if not skills_dir.exists():
        logger.warning("Skills directory not found: %s", skills_dir)
        return skills
    for filepath in sorted(skills_dir.glob("*.md")):
        skill = load_skill(filepath)
        if skill:
            skills.append(skill)
            logger.info("Loaded skill: %s (category: %s)", skill.name, skill.category)
    skills.sort(key=lambda s: (-s.priority, s.name))
    return skills


def load_knowledge(knowledge_dir: Path) -> dict[str, str]:
    """Load all .md knowledge files from a directory."""
    knowledge: dict[str, str] = {}
    if not knowledge_dir.exists():
        logger.warning("Knowledge directory not found: %s", knowledge_dir)
        return knowledge
    for filepath in sorted(knowledge_dir.glob("*.md")):
        try:
            content = filepath.read_text(encoding="utf-8")
            name = filepath.stem.replace("-", " ").replace("_", " ").title()
            knowledge[name] = content
            logger.info("Loaded knowledge: %s", name)
        except (OSError, UnicodeDecodeError) as e:
            logger.warning("Failed to read knowledge file %s: %s", filepath, e)
    return knowledge


def format_skills_for_prompt(skills: list[Skill]) -> str:
    """Format loaded skills as a string for the LLM system prompt."""
    if not skills:
        return ""
    parts = ["## Agent Skills\n"]
    parts.append("The following skills guide your decision-making. Prioritize higher-priority skills.\n")
    for skill in skills:
        parts.append(f"### {skill.name} (priority: {skill.priority}, category: {skill.category})")
        parts.append(skill.content)
        parts.append("")
    return "\n".join(parts)


def format_knowledge_for_prompt(knowledge: dict[str, str]) -> str:
    """Format knowledge base as a string for the LLM system prompt."""
    if not knowledge:
        return ""
    parts = ["## Game Knowledge\n"]
    for name, content in knowledge.items():
        parts.append(f"### {name}")
        parts.append(content)
        parts.append("")
    return "\n".join(parts)
