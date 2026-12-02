"""Check the lesson runtime; repair missing downloadable dependencies on request."""

import argparse
import getpass
import importlib.metadata
import json
import os
from pathlib import Path
import re
import shutil
import shlex
import subprocess
import sys
import tempfile
import urllib.request
import urllib.error
import zipfile

from settings import (CONFIG_DIR, DEFAULT_BASE_URL, configure, load_config,
                      save_config)


ROOT = Path(__file__).resolve().parent.parent
FFMPEG_URL = "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip"


def command_text(command):
    if os.name == "nt":
        return "& " + " ".join("'" + str(value).replace("'", "''") + "'" for value in command)
    return shlex.join([str(value) for value in command])


PACKAGE_PROBES = {
    "PyMuPDF": "import pymupdf; d=pymupdf.open(); p=d.new_page(); p.insert_text((30,30),'ready'); assert 'ready' in p.get_text(); d.close()",
    "python-docx": "from docx import Document; d=Document(); d.add_paragraph('ready'); assert list(d.iter_inner_content())[0].text == 'ready'",
    "Pillow": "from PIL import Image; from io import BytesIO; b=BytesIO(); Image.new('RGB',(2,2)).save(b,format='PNG'); assert len(b.getvalue())>0",
    "playwright": "from playwright.sync_api import sync_playwright; assert callable(sync_playwright)",
    "pyJianYingDraft": "import pyJianYingDraft as d; assert all(hasattr(d,n) for n in ('DraftFolder','TrackSpec','TrackType','Timerange','TextStyle','ClipSettings'))",
}


def supported_version(actual, constraints):
    """Compare the release-number ranges used by our requirements file."""
    release = re.match(r"^(\d+(?:\.\d+)*)$", actual)
    if not release:
        return False
    version = tuple(map(int, release[1].split(".")))
    for operator, target in re.findall(r"(>=|<|==)(\d+(?:\.\d+)*)", constraints):
        expected = tuple(map(int, target.split(".")))
        width = max(len(version), len(expected))
        left = version + (0,) * (width - len(version))
        right = expected + (0,) * (width - len(expected))
        if (operator == ">=" and left < right) or (operator == "<" and left >= right) or (operator == "==" and left != right):
            return False
    return True


def requirement_checks():
    checks = []
    for line in (ROOT / "requirements.txt").read_text(encoding="utf-8").splitlines():
        requirement = line.split("#", 1)[0].strip()
        if not requirement:
            continue
        match = re.fullmatch(r"([A-Za-z0-9_-]+)((?:>=|<|==)[0-9.,<>=]+)", requirement)
        if not match:
            raise ValueError("Unsupported requirement specification")
        name, constraints = match.groups()
        try:
            actual = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            actual = None
        ok = bool(actual and supported_version(actual, constraints))
        detail = f"supported {constraints}, installed {actual or 'missing'}"
        if ok:
            try:
                probe = subprocess.run([sys.executable, "-c", PACKAGE_PROBES[name]],
                                       capture_output=True, timeout=30)
                ok = probe.returncode == 0
            except (OSError, subprocess.TimeoutExpired):
                ok = False
            detail += "; capability check " + ("passed" if ok else "failed")
        # The 1.x API covers extraction without the 2.x layout/ML dependencies.
        # Existing functional 2.x installs remain compatible.
        install_requirement = "PyMuPDF>=1.24.3,<2" if name == "PyMuPDF" and not actual else requirement
        checks.append({"name": "package:" + name, "ok": ok, "detail": detail,
                       "repair": command_text([sys.executable, "-m", "pip", "install", "--upgrade", install_requirement]),
                       "requirement": install_requirement, "reinstall": bool(actual and not ok)})
    return checks


def browser_check():
    code = '''import json
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    for channel in ("msedge", "chrome", None):
        try:
            browser = p.chromium.launch(headless=True, **({"channel": channel} if channel else {}))
            browser.new_page().goto("about:blank")
            browser.close()
            print(json.dumps({"channel": channel or "chromium"}))
            break
        except Exception:
            pass
    else:
        raise SystemExit(1)
'''
    try:
        result = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True,
                                encoding="utf-8", errors="replace", timeout=60)
        if result.returncode == 0:
            channel = json.loads(result.stdout)["channel"]
            return {"name": "browser", "ok": True, "detail": channel + " launched successfully"}
    except (OSError, subprocess.TimeoutExpired, ValueError):
        pass
    return {"name": "browser", "ok": False, "detail": "No usable Chromium, Edge or Chrome channel",
            "repair": command_text([sys.executable, "-m", "playwright", "install", "chromium"])}


def executable_version(path):
    try:
        result = subprocess.run([str(path), "-version"], capture_output=True, text=True,
                                encoding="utf-8", errors="replace", timeout=15)
        if result.returncode == 0:
            return result.stdout.splitlines()[0]
    except (OSError, subprocess.TimeoutExpired, IndexError):
        pass
    return None


def tool_checks(config, workspace, config_path):
    roots = dict.fromkeys([workspace.resolve(), *workspace.resolve().parents,
                           ROOT, *ROOT.parents])
    paths = {}
    checks = []
    for tool in ("ffmpeg", "ffprobe"):
        executable = tool + (".exe" if os.name == "nt" else "")
        candidates = [config.get(tool), shutil.which(tool)]
        if tool == "ffprobe" and paths.get("ffmpeg"):
            candidates.append(str(Path(paths["ffmpeg"]).with_name(executable)))
        candidates.append(str(config_path.parent / "tools" / "ffmpeg" / executable))
        for root in roots:
            candidates.extend([str(root / "video-production-deps" / "ffmpeg" / "bin" / executable),
                               str(root / "video-production-deps" / "ffmpeg" / executable)])
        for candidate in dict.fromkeys(candidates):
            if candidate and executable_version(Path(candidate).expanduser()):
                paths[tool] = str(Path(candidate).expanduser().resolve())
                break
        checks.append({"name": tool, "ok": tool in paths,
                       "detail": paths.get(tool, "No executable passed its version check"),
                       "repair": command_text([sys.executable, str(Path(__file__).resolve()),
                                               "--workspace", str(workspace), "--fix"])})
    return checks, paths


def inspect(workspace, config_path):
    try:
        config = load_config(config_path)
    except (ValueError, OSError):
        return [{"name": "configuration", "ok": False,
                 "detail": "Configuration cannot be read; inspect JSON/.env syntax without logging credentials",
                 "repair": command_text([sys.executable, str(Path(__file__).resolve()), "--configure"])}], {}
    checks = [{"name": "python", "ok": sys.version_info >= (3, 10),
               "detail": sys.version.split()[0] + " at " + sys.executable}]
    checks += requirement_checks() + [browser_check()]
    tool_results, tools = tool_checks(config, workspace, config_path)
    checks.extend(tool_results)
    changed_paths = {name: path for name, path in tools.items() if config.get(name) != path}
    if changed_paths:
        save_config(changed_paths, config_path)
    for field in ("api_key", "base_url"):
        checks.append({"name": "DashScope:" + field, "ok": bool(config.get(field)),
                       "detail": "configured" if config.get(field) else "missing",
                       "repair": command_text([sys.executable, str(Path(__file__).resolve()), "--configure"])})
    if config.get("api_key") and config.get("base_url"):
        checks.append(auth_check(config))
    return checks, tools


def auth_check(config):
    """Authenticate via one read-only voice-list query; discard all returned voices."""
    from voice import region_for
    repair = command_text([sys.executable, str(Path(__file__).resolve()), "--configure-stdin"])
    result = {"name": "DashScope:authentication", "ok": False, "repair": repair}
    try:
        region = region_for(config["base_url"])
    except ValueError:
        return {**result, "detail": "Unsupported endpoint region; configure a Beijing or Singapore native DashScope URL"}
    payload = {"model": "voice-enrollment",
               "input": {"action": "list_voice", "page_size": 1, "page_index": 0}}
    request = urllib.request.Request(
        config["base_url"] + "/services/audio/tts/customization",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Authorization": "Bearer " + config["api_key"], "Content-Type": "application/json"},
        method="POST")
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            data = json.load(response)
        if not isinstance(data.get("output", {}).get("voice_list"), list) or data.get("code"):
            return {**result, "detail": "API response did not confirm successful authentication; check endpoint and account permissions"}
        return {"name": result["name"], "ok": True,
                "detail": "Read-only API authentication succeeded in " + region}
    except urllib.error.HTTPError as error:
        descriptions = {401: "API Key rejected or belongs to another region",
                        403: "Account or workspace permission denied",
                        404: "API endpoint path is invalid",
                        429: "Read-only API rate limit reached; retry later"}
        return {**result, "detail": f"HTTP {error.code}: " + descriptions.get(error.code, "API request failed; check account and endpoint")}
    except (urllib.error.URLError, TimeoutError, OSError):
        return {**result, "detail": "Network connection, proxy or TLS failure; retry after connectivity is restored"}
    except (ValueError, AttributeError):
        return {**result, "detail": "API returned an unexpected response format; verify the native API endpoint"}


def install_ffmpeg(config_path):
    if os.name != "nt":
        raise RuntimeError("Automatic FFmpeg installation currently supports Windows; use https://ffmpeg.org/download.html")
    target = config_path.parent / "tools" / "ffmpeg"
    target.parent.mkdir(parents=True, exist_ok=True)
    # gyan.dev is a Windows binary provider linked by https://ffmpeg.org/download.html.
    with tempfile.TemporaryDirectory(prefix="ffmpeg-", dir=target.parent) as temporary:
        archive = Path(temporary) / "ffmpeg.zip"
        urllib.request.urlretrieve(FFMPEG_URL, archive)
        with zipfile.ZipFile(archive) as package:
            for name in ("ffmpeg.exe", "ffprobe.exe"):
                member = next(item for item in package.infolist() if item.filename.endswith("/bin/" + name))
                with package.open(member) as source, (Path(temporary) / name).open("wb") as destination:
                    shutil.copyfileobj(source, destination)
                if not executable_version(Path(temporary) / name):
                    raise RuntimeError("Downloaded FFmpeg executable failed its version check")
        target.mkdir(parents=True, exist_ok=True)
        for name in ("ffmpeg.exe", "ffprobe.exe"):
            os.replace(Path(temporary) / name, target / name)
    save_config({name: str(target / (name + ".exe")) for name in ("ffmpeg", "ffprobe")}, config_path)


def repair(checks, config_path):
    for check in checks:
        if check["ok"] or not check["name"].startswith("package:"):
            continue
        command = [sys.executable, "-m", "pip", "install", "--upgrade", "--prefer-binary", "--disable-pip-version-check", "--no-input", "--timeout", "30", "--retries", "1"]
        if check.get("reinstall"):
            command.append("--force-reinstall")
        command.append(check["requirement"])
        print("Installing " + check["name"].split(":", 1)[1], flush=True)
        try:
            result = subprocess.run(command, capture_output=True, text=True,
                                    encoding="utf-8", errors="replace", timeout=300)
        except subprocess.TimeoutExpired:
            result = subprocess.CompletedProcess(command, 1, "",
                                                "Package installation exceeded five minutes; check download connectivity and retry.")
        if result.returncode == 0:
            print("PASS", flush=True)
        else:
            diagnostic = (result.stderr or result.stdout).strip()[-1800:]
            diagnostic = re.sub(r"https?://[^\s]+", "[package index URL]", diagnostic)
            print("FAIL; " + diagnostic + "\nRetry with " + command_text(command), flush=True)
    if any(check["name"] == "browser" and not check["ok"] for check in checks):
        if not browser_check()["ok"]:
            command = [sys.executable, "-m", "playwright", "install", "chromium"]
            print("Installing Chromium from Playwright's browser CDN", flush=True)
            result = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", errors="replace")
            print("PASS" if result.returncode == 0 else "FAIL; retry with " + command_text(command), flush=True)
    if any(check["name"] in {"ffmpeg", "ffprobe"} and not check["ok"] for check in checks):
        print("Installing FFmpeg and ffprobe from " + FFMPEG_URL, flush=True)
        try:
            install_ffmpeg(config_path)
        except (OSError, RuntimeError, ValueError, StopIteration, zipfile.BadZipFile):
            print("FAIL; download the Windows essentials build from https://ffmpeg.org/download.html", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", type=Path, default=Path.cwd())
    parser.add_argument("--config", type=Path, default=CONFIG_DIR / "config.json")
    parser.add_argument("--fix", action="store_true", help="Install only missing downloadable dependencies, then recheck")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--configure", action="store_true", help="Prompt securely for missing API configuration, then recheck")
    group.add_argument("--configure-stdin", action="store_true", help="Read {api_key,base_url} JSON from stdin, then recheck")
    args = parser.parse_args()
    try:
        if args.configure_stdin:
            values = json.load(sys.stdin)
            if not isinstance(values, dict) or set(values) - {"api_key", "base_url"}:
                raise ValueError("stdin JSON accepts only api_key and base_url")
            print(json.dumps(configure(values, args.config.parent), ensure_ascii=False))
        elif args.configure:
            config = load_config(args.config)
            values = {}
            if not config.get("api_key"):
                values["api_key"] = getpass.getpass("DASHSCOPE_API_KEY (hidden): ")
            if not config.get("base_url"):
                values["base_url"] = input("DASHSCOPE_BASE_URL [" + DEFAULT_BASE_URL + "]: ").strip() or DEFAULT_BASE_URL
            if values:
                print(json.dumps(configure(values, args.config.parent), ensure_ascii=False))
        checks, tools = inspect(args.workspace, args.config)
        if args.fix and any(not item["ok"] for item in checks):
            repair(checks, args.config)
            checks, tools = inspect(args.workspace, args.config)
        ready = all(item["ok"] for item in checks)
        print(json.dumps({"ready": ready, "python": sys.executable, "checks": checks, "tools": tools}, ensure_ascii=False, indent=2))
        return 0 if ready else 1
    except (ValueError, OSError, EOFError):
        print("Configuration input or runtime check failed. Verify the input format and paths; credentials were not logged.", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
