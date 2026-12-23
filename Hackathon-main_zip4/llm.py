"""Unified interface for judge models: Gemini, ChatGPT (OpenAI), and Claude (Anthropic)."""

from __future__ import annotations

import json
import os
import re
import urllib.error
import urllib.request
from typing import Optional, Tuple

import gemini_client as G

PROVIDERS = {  # name: (key variable, model variable, default model)
    "Gemini": ("GEMINI_API_KEY", "GEMINI_MODEL", G.DEFAULT_MODEL),
    "ChatGPT": ("OPENAI_API_KEY", "OPENAI_MODEL", "gpt-6.2-sol"),
    "Claude": ("ANTHROPIC_API_KEY", "ANTHROPIC_MODEL", "claude-sonnet-5-6"),
}
URLS = {
    "ChatGPT": "https://api.openai.com/v1/chat/completions",
    "Claude": "https://api.anthropic.com/v1/messages",
}


def _is_placeholder(value: str) -> bool:
    upper = value.strip().upper()
    return (
        not upper
        or "YOUR_" in upper and "KEY" in upper
        or "PASTE_" in upper
        or upper in {"NONE", "NULL", "CHANGEME", "KEY_HERE"}
    )


def conf(name: str, default: str = "") -> str:
    """Read config value with environment variables taking precedence over Streamlit secrets."""
    env_val = os.getenv(name)
    if env_val is not None and env_val.strip():
        return env_val.strip()
    try:
        import streamlit as st

        if name in st.secrets:
            val = str(st.secrets[name]).strip()
            if val:
                return val
    except Exception:
        pass
    return default


def extract_json_object(raw_text: str) -> Optional[str]:
    """Robustly extract the first valid JSON object from an LLM response."""
    if not raw_text:
        return None
    cleaned = raw_text.strip()
    # Remove markdown code fences if present
    fence_match = re.search(r"```(?:json)?\s*([\s\S]*?)```", cleaned, flags=re.IGNORECASE)
    candidates = [fence_match.group(1).strip(), cleaned] if fence_match else [cleaned]

    decoder = json.JSONDecoder()
    for text in candidates:
        try:
            parsed = json.loads(text)
            if isinstance(parsed, dict):
                return json.dumps(parsed)
        except (json.JSONDecodeError, ValueError):
            pass

        idx = text.find("{")
        while idx != -1:
            try:
                obj, _ = decoder.raw_decode(text, idx)
                if isinstance(obj, dict):
                    return json.dumps(obj)
            except (json.JSONDecodeError, ValueError):
                pass
            idx = text.find("{", idx + 1)
    return None


def _friendly_http_error(code: int, body: str) -> str:
    lower = body.lower()
    if code in (401, 403):
        return f"HTTP {code}: Authentication failed. Check that your API key is valid and has access."
    if code == 404:
        return f"HTTP {code}: Model or endpoint not found. Verify the configured model name."
    if code == 429 or "rate limit" in lower or "quota" in lower:
        return f"HTTP {code}: Rate limit or quota exceeded. Please wait and retry."
    return f"HTTP {code}: {body[:220]}"


def post(url: str, headers: dict, body: dict) -> dict:
    req = urllib.request.Request(
        url,
        json.dumps(body).encode("utf-8"),
        {"Content-Type": "application/json", **headers},
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as res:
            raw = res.read().decode("utf-8", errors="replace")
            try:
                return json.loads(raw)
            except json.JSONDecodeError as exc:
                raise RuntimeError(f"API returned non-JSON response: {raw[:200]}") from exc
    except urllib.error.HTTPError as e:
        err_body = e.read().decode("utf-8", errors="ignore")
        raise RuntimeError(_friendly_http_error(e.code, err_body)) from e
    except urllib.error.URLError as e:
        raise RuntimeError(f"Network error contacting API: {e.reason}") from e
    except TimeoutError as e:
        raise RuntimeError("Request timed out while waiting for the AI model.") from e


def chat(
    provider: str,
    url: str,
    key: str,
    model: str,
    user: str,
    system: str = "",
    temperature: Optional[float] = 0.2,
    json_mode: bool = False,
) -> str:
    if not url or not url.startswith(("http://", "https://")):
        raise ValueError("API endpoint must start with http:// or https://")
    if not model or not model.strip():
        raise ValueError("Model name is required.")

    msgs = [{"role": "user", "content": user}]
    if provider == "Claude":
        if not key or _is_placeholder(key):
            raise ValueError("A valid Anthropic API key is required.")
        body: dict = {"model": model.strip(), "max_tokens": 2048, "messages": msgs}
        if system:
            body["system"] = system
        if temperature is not None:
            body["temperature"] = temperature
        d = post(url, {"x-api-key": key.strip(), "anthropic-version": "2023-06-01"}, body)
        content = d.get("content") or []
        text = "".join(b.get("text", "") for b in content if isinstance(b, dict)).strip()
        if not text:
            raise RuntimeError("Claude returned an empty response.")
        return text

    headers = {}
    if key and not _is_placeholder(key):
        headers["Authorization"] = f"Bearer {key.strip()}"
    if system:
        msgs.insert(0, {"role": "system", "content": system})
    payload: dict = {"model": model.strip(), "messages": msgs}
    if temperature is not None:
        payload["temperature"] = temperature
    if json_mode and provider == "ChatGPT":
        payload["response_format"] = {"type": "json_object"}

    try:
        d = post(url, headers, payload)
    except RuntimeError as exc:
        # Some models reject response_format or custom temperature; retry once with minimal payload.
        if json_mode or temperature is not None:
            msg = str(exc).lower()
            if "http 400" in msg and ("response_format" in msg or "temperature" in msg):
                minimal = {"model": model.strip(), "messages": msgs}
                d = post(url, headers, minimal)
            else:
                raise
        else:
            raise

    choices = d.get("choices") or []
    if not choices:
        raise RuntimeError(f"{provider} returned no choices.")
    message_content = (choices[0].get("message") or {}).get("content")
    if isinstance(message_content, list):
        text = "".join(
            part.get("text", "") for part in message_content if isinstance(part, dict)
        ).strip()
    else:
        text = str(message_content or "").strip()
    if not text:
        raise RuntimeError(f"{provider} returned an empty response.")
    return text


def get_api_status() -> dict:
    p = conf("JUDGE_PROVIDER", "Gemini")
    if p not in PROVIDERS:
        p = "Gemini"
    if p == "Gemini":
        return dict(G.get_api_status(), provider="Gemini")
    key_var, model_var, default = PROVIDERS[p]
    raw_key = conf(key_var)
    ready = bool(raw_key and not _is_placeholder(raw_key))
    model = conf(model_var, default)
    return {
        "provider": p,
        "ready": ready,
        "model": model,
        "mode": f"Live {p}" if ready else "Offline",
        "reason": f"Connected via {key_var}." if ready else f"No valid {key_var} configured.",
    }


def _generate(
    system_instruction: str,
    user_prompt: str,
    temperature: float = 0.2,
    json_mode: bool = False,
) -> Tuple[Optional[str], Optional[str], str]:
    s = get_api_status()
    p, model = s["provider"], s["model"]
    if not s["ready"]:
        return None, s["reason"], model
    key_var = PROVIDERS[p][0]
    try:
        out = chat(
            p,
            URLS[p],
            conf(key_var),
            model,
            user_prompt,
            system_instruction,
            temperature=temperature,
            json_mode=json_mode,
        )
        return out, None, model
    except Exception as e:
        return None, f"{p} request failed: {e}", model


def generate_text(
    system_instruction: str,
    user_prompt: str,
    temperature: float = 0.4,
) -> Tuple[Optional[str], Optional[str], str]:
    if get_api_status()["provider"] == "Gemini":
        return G.generate_text(
            system_instruction=system_instruction,
            user_prompt=user_prompt,
            temperature=temperature,
        )
    return _generate(system_instruction, user_prompt, temperature=temperature, json_mode=False)


def generate_json(
    system_instruction: str,
    user_prompt: str,
    temperature: float = 0.1,
) -> Tuple[Optional[str], Optional[str], str]:
    if get_api_status()["provider"] == "Gemini":
        out, err, model = G.generate_json(
            system_instruction=system_instruction,
            user_prompt=user_prompt,
            temperature=temperature,
        )
    else:
        out, err, model = _generate(
            system_instruction,
            user_prompt,
            temperature=temperature,
            json_mode=True,
        )
    if err or not out:
        return None, err or "The model returned an empty response.", model
    extracted = extract_json_object(out)
    if not extracted:
        return None, "The model returned a non-JSON response.", model
    return extracted, None, model


def test_judge_model() -> Tuple[bool, str]:
    """Run a quick live connectivity check against the currently configured judge model."""
    status = get_api_status()
    if not status["ready"]:
        return False, status["reason"]
    raw, err, model = generate_json(
        system_instruction='Return ONLY valid JSON: {"ok": true}',
        user_prompt="Health check.",
        temperature=0.0,
    )
    if err:
        return False, f"{status['provider']} ({model}) failed: {err}"
    try:
        parsed = json.loads(raw or "{}")
        if isinstance(parsed, dict):
            return True, f"Connected to {status['provider']} ({model}) and verified JSON output."
    except json.JSONDecodeError:
        pass
    return False, f"{status['provider']} ({model}) responded, but JSON parsing failed."
