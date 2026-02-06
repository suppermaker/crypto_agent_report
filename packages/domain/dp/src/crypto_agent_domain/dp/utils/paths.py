from pathlib import Path


def get_dp_root() -> Path:
    return Path("dp/src/crypto_agent_domain/dp")


def get_skills_dir() -> str:
    return str(get_dp_root() / "skills")


