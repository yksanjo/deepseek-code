"""Configuration management for DeepSeek Code."""

import json
import os
from pathlib import Path
from typing import Optional

CONFIG_DIR = Path.home() / ".deepseek-code"
CONFIG_FILE = CONFIG_DIR / "config.json"


def ensure_config_dir() -> None:
    """Ensure the config directory exists."""
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)


def load_config() -> dict:
    """Load configuration from file."""
    if not CONFIG_FILE.exists():
        return {}

    try:
        with open(CONFIG_FILE, "r") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return {}


def save_config(config: dict) -> None:
    """Save configuration to file."""
    ensure_config_dir()
    with open(CONFIG_FILE, "w") as f:
        json.dump(config, f, indent=2)


def get_api_key() -> Optional[str]:
    """
    Get API key from config file or environment variable.
    Priority: env var > config file
    """
    # Environment variable takes priority (allows override)
    env_key = os.environ.get("DEEPSEEK_API_KEY")
    if env_key:
        return env_key

    # Fall back to config file
    config = load_config()
    return config.get("api_key")


def set_api_key(api_key: str) -> None:
    """Store API key in config file."""
    config = load_config()
    config["api_key"] = api_key
    save_config(config)


def remove_api_key() -> bool:
    """Remove API key from config file. Returns True if key was removed."""
    config = load_config()
    if "api_key" in config:
        del config["api_key"]
        save_config(config)
        return True
    return False


def has_stored_api_key() -> bool:
    """Check if an API key is stored in the config file."""
    config = load_config()
    return "api_key" in config and config["api_key"]
