"""Select, reuse and clone Alibaba Cloud voices, and synthesize aligned narration."""

import argparse
import base64
import io
import json
import mimetypes
from pathlib import Path
import re
import subprocess
import time
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen
import wave

from settings import load_config, save_config


DEFAULT_MODEL = "qwen-audio-3.1-tts-plus"
QWEN_MODELS = {"qwen-audio-3.1-tts-plus", "qwen-audio-3.1-tts-flash",
               "qwen-audio-3.0-tts-plus", "qwen-audio-3.0-tts-flash"}
COSY_MODELS = {"cosyvoice-v3.5-plus", "cosyvoice-v3.5-flash", "cosyvoice-v3-plus",
               "cosyvoice-v3-flash", "cosyvoice-v2"}


def region_for(base_url):
    host = urlsplit(base_url).hostname or ""
    if host == "dashscope.aliyuncs.com" or host.endswith(".cn-beijing.maas.aliyuncs.com"):
        return "cn-beijing"
    if host == "dashscope-intl.aliyuncs.com" or host.endswith(".ap-southeast-1.maas.aliyuncs.com"):
        return "ap-southeast-1"
    raise ValueError("This voice integration supports the Beijing and Singapore DashScope endpoints")


def supported_models(base_url):
    region = region_for(base_url)
    cosy = COSY_MODELS if region == "cn-beijing" else {"cosyvoice-v3-plus", "cosyvoice-v3-flash"}
    return QWEN_MODELS | cosy | {"qwen3-tts-flash"}


def check_config(config, require_voice=True):
    if not config.get("api_key"):
        raise ValueError("Configure DASHSCOPE_API_KEY before accessing Alibaba Cloud voices")
    if not config.get("base_url"):
        raise ValueError("Configure DASHSCOPE_BASE_URL for the same region as the API Key")
    region = region_for(config["base_url"])
    if config.get("model") and config["model"] not in supported_models(config["base_url"]):
        raise ValueError(f"Unsupported model for {region}: {config['model']}")
    if require_voice:
        if not config.get("voice") or not config.get("model"):
            raise ValueError("Select a preset, reuse an existing cloned voice, or create a cloned voice first")
        if config.get("voice_kind") not in {"preset", "cloned"}:
            raise ValueError("voice_kind must be preset or cloned")
        if config.get("voice_region") and config["voice_region"] != region:
            raise ValueError("The selected voice belongs to another region; select a voice for this endpoint")
    return region


def post_json(config, path, payload):
    check_config(config, require_voice=False)
    request = Request(config["base_url"].rstrip("/") + path,
                      data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
                      headers={"Authorization": "Bearer " + config["api_key"],
                               "Content-Type": "application/json"}, method="POST")
    try:
        with urlopen(request, timeout=120) as response:
            result = json.load(response)
    except HTTPError as error:
        raise RuntimeError(f"Alibaba Cloud request failed with HTTP {error.code}; check region, model and API Key") from None
    if result.get("code") or (result.get("status_code") and result["status_code"] != 200):
        raise RuntimeError(f"Alibaba Cloud error {result.get('code', result.get('status_code'))}; request_id={result.get('request_id', '')}")
    return result


def customization(config, action, **fields):
    return post_json(config, "/services/audio/tts/customization",
                     {"model": "voice-enrollment", "input": {"action": action, **fields}})["output"]


def list_voices(config):
    voices = []
    page = 0
    while True:
        output = customization(config, "list_voice", page_size=100, page_index=page)
        batch = output.get("voice_list", [])
        voices.extend(batch)
        if len(batch) < 100:
            return voices
        page += 1


def select_voice(config, model, voice, kind, config_path=None):
    candidate = {**config, "model": model, "voice": voice, "voice_kind": kind,
                 "voice_region": region_for(config["base_url"])}
    check_config(candidate)
    if kind == "cloned":
        details = customization(candidate, "query_voice", voice_id=voice)
        if details.get("target_model") != model:
            raise ValueError(f"The voice is bound to {details.get('target_model')}; select that exact model")
        if details.get("status") != "OK":
            raise ValueError(f"Voice {voice} is not ready: {details.get('status')}")
    selection = {key: candidate[key] for key in ("model", "voice", "voice_kind", "voice_region")}
    save_config(selection, config_path)
    return candidate


def resolve_voice(config, config_path=None):
    check_config(config, require_voice=False)
    if config.get("voice"):
        check_config(config)
        if config["voice_kind"] == "cloned":
            details = customization(config, "query_voice", voice_id=config["voice"])
            if details.get("target_model") != config["model"] or details.get("status") != "OK":
                raise ValueError(f"Selected voice is unavailable or bound to another model: {details.get('status')}")
        return config
    compatible = [voice for voice in list_voices(config)
                  if voice.get("target_model") in supported_models(config["base_url"])
                  and voice.get("status") == "OK"
                  and (not config.get("model") or voice.get("target_model") == config["model"])]
    if len(compatible) == 1:
        voice = compatible[0]
        return select_voice(config, voice["target_model"], voice["voice_id"], "cloned", config_path)
    if compatible:
        choices = [{"model": voice["target_model"], "voice": voice["voice_id"]} for voice in compatible]
        raise ValueError("Choose one existing voice once using voice.py select --kind cloned: " + json.dumps(choices, ensure_ascii=False))
    raise ValueError("No compatible cloned voice found. Use voice.py select --kind preset or voice.py clone")


def clone_voice(config, audio, prefix, model, config_path=None):
    candidate = {**config, "model": model}
    check_config(candidate, require_voice=False)
    if model == "qwen3-tts-flash":
        raise ValueError("For cloning, select a Qwen-Audio-TTS or CosyVoice target model")
    if not re.fullmatch(r"[A-Za-z0-9]{1,10}", prefix):
        raise ValueError("Voice prefix must contain 1-10 ASCII letters or digits")
    sample = Path(audio).resolve(strict=True)
    if sample.suffix.lower() not in {".wav", ".mp3", ".m4a"} or sample.stat().st_size > 10 * 1024 * 1024:
        raise ValueError("Clone sample must be WAV, MP3 or M4A and at most 10 MB")
    mime = mimetypes.guess_type(sample.name)[0] or "audio/wav"
    data_uri = f"data:{mime};base64," + base64.b64encode(sample.read_bytes()).decode("ascii")
    created = customization(candidate, "create_voice", target_model=model, prefix=prefix, audio=data_uri)
    voice_id = created["voice_id"]
    # Keep the returned identity immediately so a later invocation can query it without recreating it.
    selection = {"model": model, "voice": voice_id, "voice_kind": "cloned",
                 "voice_region": region_for(candidate["base_url"])}
    save_config(selection, config_path)
    for attempt in range(30):
        details = customization(candidate, "query_voice", voice_id=voice_id)
        if details.get("status") == "OK":
            return {**candidate, **selection}
        if details.get("status") != "DEPLOYING":
            raise RuntimeError(f"Voice {voice_id} status: {details.get('status')}; its ID has been saved")
        if attempt < 29:
            time.sleep(1)
    raise TimeoutError(f"Voice {voice_id} is still deploying; its ID is saved. Query it before creating another voice")


def sentence_chunks(text):
    """Retain punctuation and use a whole measured utterance for each subtitle."""
    return [match.strip() for match in re.findall(r"[^。！？!?；;\n]+[。！？!?；;]?", text) if match.strip()]


def synthesize(config, text, audio, metadata, ffmpeg):
    check_config(config)
    sentences = sentence_chunks(text)
    if not sentences:
        raise ValueError("Narration is empty")
    if any(len(sentence) > 600 for sentence in sentences):
        raise ValueError("A narration sentence exceeds 600 characters; split it before rendering")
    combined_wav = audio.with_suffix(".partial.wav")
    converted_audio = audio.with_suffix(".partial.mp3")
    cues = []
    sample_offset = 0
    expected = None
    try:
        with wave.open(str(combined_wav), "wb") as combined:
            for sentence in sentences:
                fields = {"text": sentence, "voice": config["voice"], "format": "wav", "sample_rate": 24000}
                path = "/services/audio/tts/SpeechSynthesizer"
                if config["model"] == "qwen3-tts-flash":
                    path = "/services/aigc/multimodal-generation/generation"
                    fields = {"text": sentence, "voice": config["voice"], "language_type": "Chinese"}
                result = post_json(config, path, {"model": config["model"], "input": fields})
                audio_url = result.get("output", {}).get("audio", {}).get("url")
                if not audio_url:
                    raise RuntimeError("Alibaba Cloud returned no synthesized audio URL")
                with urlopen(audio_url, timeout=120) as response:
                    content = response.read()
                with wave.open(io.BytesIO(content), "rb") as source:
                    parameters = (source.getnchannels(), source.getsampwidth(), source.getframerate())
                    if expected is None:
                        expected = parameters
                        combined.setnchannels(parameters[0])
                        combined.setsampwidth(parameters[1])
                        combined.setframerate(parameters[2])
                    # Streaming WAV headers can declare a placeholder frame count.
                    samples = source.readframes(len(content))
                    stride = parameters[0] * parameters[1]
                    if parameters != expected or not samples or len(samples) % stride:
                        raise RuntimeError("Synthesized sentence has inconsistent or empty PCM audio")
                    start = sample_offset / source.getframerate()
                    sample_offset += len(samples) // stride
                    end = sample_offset / source.getframerate()
                    combined.writeframes(samples)
                cues.append({"start": start, "end": end, "text": sentence})
        result = subprocess.run([str(ffmpeg), "-y", "-v", "error", "-i", str(combined_wav),
                                 str(converted_audio)], capture_output=True, text=True)
        if result.returncode:
            raise RuntimeError(result.stderr[-3000:])
        converted_audio.replace(audio)
        metadata.write_text(json.dumps(cues, ensure_ascii=False, indent=2), encoding="utf-8")
    finally:
        combined_wav.unlink(missing_ok=True)
        converted_audio.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, help="Private config.json with an adjacent .env")
    actions = parser.add_subparsers(dest="action", required=True)
    actions.add_parser("status")
    actions.add_parser("list")
    actions.add_parser("resolve")
    select = actions.add_parser("select")
    select.add_argument("--kind", choices=("preset", "cloned"), required=True)
    select.add_argument("--model", required=True)
    select.add_argument("--voice", required=True)
    clone = actions.add_parser("clone")
    clone.add_argument("--audio", type=Path, required=True)
    clone.add_argument("--prefix", required=True)
    clone.add_argument("--model", default=DEFAULT_MODEL)
    args = parser.parse_args()
    config = load_config(args.config)
    if args.action == "status":
        result = {key: config.get(key) for key in ("base_url", "model", "voice", "voice_kind", "voice_region")}
        result["api_key_configured"] = bool(config.get("api_key"))
    elif args.action == "list":
        result = list_voices(config)
    else:
        if args.action == "select":
            config = select_voice(config, args.model, args.voice, args.kind, args.config)
        elif args.action == "clone":
            config = clone_voice(config, args.audio, args.prefix, args.model, args.config)
        else:
            config = resolve_voice(config, args.config)
        result = {key: config.get(key) for key in ("model", "voice", "voice_kind", "voice_region")}
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
