"""Private configuration shared by environment checks and rendering (stdlib only)."""

import json
import os
from pathlib import Path
import tempfile
from urllib.parse import urlsplit, urlunsplit


DEFAULT_BASE_URL = "https://dashscope.aliyuncs.com/api/v1"
CONFIG_DIR = Path.home() / ".lesson-to-video"
ENV_FIELDS = {"api_key": "DASHSCOPE_API_KEY", "base_url": "DASHSCOPE_BASE_URL"}
PUBLIC_FIELDS = {"model", "voice", "voice_kind", "voice_region", "ffmpeg", "ffprobe"}


def normalize_base_url(value):
    """Accept a DashScope root, native API base, or compatible-mode API base."""
    parsed = urlsplit(value.strip())
    if parsed.scheme != "https" or not parsed.hostname or any(c in parsed.netloc for c in "<>{}"):
        raise ValueError("base_url must be a complete HTTPS URL for your actual workspace")
    if parsed.username or parsed.password or parsed.query or parsed.fragment:
        raise ValueError("base_url must contain only scheme, host and API path")
    path = parsed.path.rstrip("/")
    for suffix in ("/services/audio/tts/SpeechSynthesizer",
                   "/services/aigc/multimodal-generation/generation"):
        if path.endswith(suffix):
            path = path[:-len(suffix)]
    if path.endswith("/compatible-mode/v1"):
        path = path[:-len("/compatible-mode/v1")] + "/api/v1"
    if not path:
        path = "/api/v1"
    return urlunsplit((parsed.scheme, parsed.netloc, path, "", ""))


def read_env(path):
    values = {}
    if not path.exists():
        return values
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        key, separator, value = line.removeprefix("export ").partition("=")
        if not separator:
            raise ValueError("Private .env contains a line without '='")
        value = value.strip()
        if value.startswith('"'):
            try:
                value = json.loads(value)
            except json.JSONDecodeError:
                raise ValueError("Private .env contains an invalid quoted value") from None
        elif value.startswith("'") and value.endswith("'"):
            value = value[1:-1]
        values[key.strip()] = value
    return values


def config_files(config_path=None):
    path = Path(config_path).expanduser() if config_path else CONFIG_DIR / "config.json"
    return path, path.parent / ".env"


def load_config(config_path=None):
    path, env_path = config_files(config_path)
    config = json.loads(path.read_text(encoding="utf-8-sig")) if path.exists() else {}
    if not isinstance(config, dict):
        raise ValueError("config.json must contain a JSON object")
    env_values = read_env(env_path)
    for field, variable in ENV_FIELDS.items():
        value = os.environ.get(variable) or env_values.get(variable) or config.get(field)
        if value:
            config[field] = value.strip()
    if config.get("base_url"):
        config["base_url"] = normalize_base_url(config["base_url"])
    return config


def write_private(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, name = tempfile.mkstemp(prefix=".configure-", dir=path.parent)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8", newline="\n") as stream:
            stream.write(text)
        os.chmod(name, 0o600)
        os.replace(name, path)
    finally:
        Path(name).unlink(missing_ok=True)


def configure(values, config_dir=None):
    """Write supplied credentials without returning their values or printing them."""
    directory = Path(config_dir).expanduser() if config_dir else CONFIG_DIR
    env_path = directory / ".env"
    existing = read_env(env_path)
    changed = []
    for field, variable in ENV_FIELDS.items():
        if field not in values:
            continue
        value = values[field]
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{field} must be a non-empty string")
        value = normalize_base_url(value) if field == "base_url" else value.strip()
        if "\n" in value or "\r" in value:
            raise ValueError(f"{field} must be a single line")
        existing[variable] = value
        changed.append(variable)
    text = "".join(f"{key}={json.dumps(value, ensure_ascii=False)}\n"
                   for key, value in existing.items())
    write_private(env_path, text)
    return {"configured": changed, "path": str(env_path)}


def save_config(updates, config_path=None):
    """Persist non-secret settings without copying environment credentials into JSON."""
    if set(updates) - PUBLIC_FIELDS:
        raise ValueError("save_config accepts only voice, model and tool-path fields")
    path, _ = config_files(config_path)
    current = json.loads(path.read_text(encoding="utf-8-sig")) if path.exists() else {}
    current.update(updates)
    write_private(path, json.dumps(current, ensure_ascii=False, indent=2) + "\n")
    return {"saved": list(updates), "path": str(path)}
