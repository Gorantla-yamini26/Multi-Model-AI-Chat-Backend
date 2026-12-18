"""Provider adapters. Mock mode is fully offline; Gemini is optional."""
from __future__ import annotations

from dataclasses import dataclass
import os
from typing import Protocol


@dataclass
class ChatResult:
    text: str
    input_tokens: int = 0
    output_tokens: int = 0
    status: str = "success"


class ProviderError(Exception):
    """A user-displayable provider failure."""


class ChatProvider(Protocol):
    def generate(self, prompt: str, history: list[dict]) -> ChatResult: ...


class MockProvider:
    def generate(self, prompt: str, history: list[dict]) -> ChatResult:
        if prompt == "__RAISE_PROVIDER_ERROR__":
            raise ProviderError("Simulated provider failure (fixture).")
        answer = f"Mock response: {prompt}"
        return ChatResult(
            text=answer,
            input_tokens=max(1, len(prompt.split())),
            output_tokens=max(1, len(answer.split())),
        )


class GeminiProvider:
    def __init__(self, model_name: str):
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ProviderError(
                "GEMINI_API_KEY is missing. Add it to your local .env file; "
                "do not put it in source code."
            )
        try:
            from google import genai
            self.client = genai.Client(api_key=api_key)
        except ImportError as exc:
            raise ProviderError(
                "Gemini SDK is not installed. Run: pip install -r requirements.txt"
            ) from exc
        self.model_name = model_name

    def generate(self, prompt: str, history: list[dict]) -> ChatResult:
        # Send prior turns plus the current prompt to Gemini.
        contents = []
        for item in history:
            contents.append({"role": item["role"], "parts": [{"text": item["content"]}]})
        contents.append({"role": "user", "parts": [{"text": prompt}]})
        try:
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=contents,
            )
            text = getattr(response, "text", None) or ""
            if not text.strip():
                raise ProviderError("The provider returned an empty response.")
            # Token counts may be unavailable depending on provider response/model.
            usage = getattr(response, "usage_metadata", None)
            input_count = getattr(usage, "prompt_token_count", 0) or 0
            output_count = getattr(usage, "candidates_token_count", 0) or 0
            return ChatResult(text, input_count, output_count)
        except ProviderError:
            raise
        except Exception as exc:
            message = str(exc)
            status = classify_provider_error(message)
            raise ProviderError(f"{status}: {message}") from exc


def classify_provider_error(message: str) -> str:
    """Classify common HTTP/API failures without assuming every SDK error shape."""
    text = message.lower()
    if "401" in text or "unauthorized" in text or "api key" in text or "403" in text:
        return "Authentication/configuration error (check credentials and permissions)"
    if "429" in text or "resource_exhausted" in text or "rate" in text:
        return "Rate limit/quota error (wait or review quota)"
    if "503" in text or "unavailable" in text or "service unavailable" in text:
        return "Temporary provider outage (retry later)"
    return "Provider request failed"


def create_provider(name: str, model_name: str = "gemini-2.5-flash") -> ChatProvider:
    normalized = name.strip().lower()
    if normalized == "mock":
        return MockProvider()
    if normalized == "gemini":
        return GeminiProvider(model_name)
    raise ValueError(f"Unknown provider '{name}'. Choose 'mock' or 'gemini'.")
