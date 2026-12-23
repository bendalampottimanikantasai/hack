"""Official Google Gen AI SDK wrapper with safe secret handling and error management."""

from __future__ import annotations

import os
from typing import Optional, Tuple

DEFAULT_MODEL = "gemini-3.5-flash-lite"

try:
    from google import genai
    from google.genai import types

    GENAI_SDK_AVAILABLE = True
except ImportError:  # pragma: no cover - handled gracefully when package missing
    genai = None  # type: ignore
    types = None  # type: ignore
    GENAI_SDK_AVAILABLE = False


def _is_placeholder(value: str) -> bool:
    """Return True if a key looks empty or like a copied template placeholder."""
    upper = value.strip().upper()
    return (
        not upper
        or "YOUR_GEMINI_API_KEY" in upper
        or "YOUR_API_KEY" in upper
        or "PASTE_" in upper
        or upper in {"NONE", "NULL", "CHANGEME", "KEY_HERE"}
    )


def get_api_config() -> Tuple[Optional[str], str]:
    """Read Gemini API key and model name (env overrides Streamlit secrets so Settings updates apply)."""
    api_key: Optional[str] = None
    model_name: str = DEFAULT_MODEL

    env_key = os.getenv("GEMINI_API_KEY", "").strip()
    if env_key and not _is_placeholder(env_key):
        api_key = env_key

    env_model = os.getenv("GEMINI_MODEL", "").strip()
    if env_model:
        model_name = env_model

    try:
        import streamlit as st

        if not api_key and "GEMINI_API_KEY" in st.secrets:
            raw_key = str(st.secrets["GEMINI_API_KEY"]).strip()
            if not _is_placeholder(raw_key):
                api_key = raw_key
        if not env_model and "GEMINI_MODEL" in st.secrets:
            raw_model = str(st.secrets["GEMINI_MODEL"]).strip()
            if raw_model:
                model_name = raw_model
    except Exception:
        # Running outside Streamlit or secrets.toml not configured
        pass

    return api_key, model_name


def get_api_status() -> dict:
    """Return status metadata without ever exposing the actual API key."""
    api_key, model_name = get_api_config()
    if not GENAI_SDK_AVAILABLE:
        return {
            "ready": False,
            "mode": "Demo Mode",
            "model": model_name,
            "reason": "The `google-genai` package is not installed.",
        }
    if not api_key:
        return {
            "ready": False,
            "mode": "Demo Mode",
            "model": model_name,
            "reason": "No Gemini API key found in `.streamlit/secrets.toml` or environment.",
        }
    return {
        "ready": True,
        "mode": "Live Gemini Mode",
        "model": model_name,
        "reason": "Connected via Streamlit secrets / environment variable.",
    }


def _friendly_error_message(exc: Exception) -> str:
    """Convert raw SDK exceptions into safe, user-friendly messages without leaking secrets."""
    msg = str(exc)
    lower = msg.lower()
    if "429" in msg or "resource_exhausted" in lower or "rate limit" in lower or "quota" in lower:
        return "Gemini API rate limit or quota reached. Please wait a moment or switch to Demo Mode."
    if "api_key_invalid" in lower or "401" in msg or "403" in msg or "permission" in lower:
        return "Gemini API authentication failed. Verify your `GEMINI_API_KEY` in `.streamlit/secrets.toml`."
    if "timeout" in lower or "connection" in lower or "network" in lower:
        return "Network error while contacting Gemini API. Check your internet connection."
    return f"Gemini API request failed: {msg[:220]}"


def generate_text(
    *,
    system_instruction: str,
    user_prompt: str,
    temperature: float = 0.4,
) -> Tuple[Optional[str], Optional[str], str]:
    """Generate a plain-text response from Gemini. Returns (text, error_message, model_name)."""
    api_key, model_name = get_api_config()
    if not GENAI_SDK_AVAILABLE:
        return None, "google-genai SDK is not installed.", model_name
    if not api_key:
        return None, "Gemini API key is not configured.", model_name

    try:
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model=model_name,
            contents=user_prompt,
            config=types.GenerateContentConfig(
                system_instruction=system_instruction,
                temperature=temperature,
            ),
        )
        text = (response.text or "").strip()
        if not text:
            return None, "Gemini returned an empty response. Please try again.", model_name
        return text, None, model_name
    except Exception as exc:
        return None, _friendly_error_message(exc), model_name


def generate_json(
    *,
    system_instruction: str,
    user_prompt: str,
    temperature: float = 0.1,
) -> Tuple[Optional[str], Optional[str], str]:
    """Generate a JSON response from Gemini with JSON MIME enforcement."""
    api_key, model_name = get_api_config()
    if not GENAI_SDK_AVAILABLE:
        return None, "google-genai SDK is not installed.", model_name
    if not api_key:
        return None, "Gemini API key is not configured.", model_name

    try:
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model=model_name,
            contents=user_prompt,
            config=types.GenerateContentConfig(
                system_instruction=system_instruction,
                temperature=temperature,
                response_mime_type="application/json",
            ),
        )
        raw_text = (response.text or "").strip()
        if not raw_text:
            return None, "Gemini returned an empty JSON evaluation payload.", model_name
        return raw_text, None, model_name
    except Exception as exc:
        return None, _friendly_error_message(exc), model_name
