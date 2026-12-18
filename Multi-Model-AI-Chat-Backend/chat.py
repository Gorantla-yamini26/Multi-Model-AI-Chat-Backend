"""Command-line entry point for the Multi-Model AI Chat Backend."""
from __future__ import annotations
import os
import time
from dotenv import load_dotenv

from conversation import Conversation
from providers import create_provider, ProviderError
from cost_estimator import estimate_cost

MAX_INPUT_CHARS = 4000


def validate_prompt(prompt: str) -> str:
    prompt = prompt.strip()
    if not prompt:
        raise ValueError("Message cannot be empty.")
    if len(prompt) > MAX_INPUT_CHARS:
        raise ValueError(f"Message is too long (maximum {MAX_INPUT_CHARS} characters).")
    return prompt


def main() -> None:
    load_dotenv()
    provider_name = os.getenv("CHAT_PROVIDER", "mock").strip().lower()
    model_name = os.getenv("GEMINI_MODEL", "gemini-2.5-flash").strip()

    try:
        provider = create_provider(provider_name, model_name=model_name)
    except (ValueError, ProviderError) as exc:
        print(f"Configuration error: {exc}")
        return

    conversation = Conversation()
    print(f"Multi-Model AI Chat ({provider_name} mode)")
    print("Type /exit to quit, /new to start a fresh conversation.")

    while True:
        try:
            raw = input("\nYou: ")
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if raw.strip().lower() == "/exit":
            print("Goodbye!")
            break
        if raw.strip().lower() == "/new":
            conversation = Conversation()
            print("Started a new conversation.")
            continue

        try:
            prompt = validate_prompt(raw)
            start_time = time.perf_counter()
            reply = provider.generate(prompt, conversation.messages)
            latency = time.perf_counter() - start_time
            conversation.add_turn(prompt, reply.text)
            print(f"\nAssistant: {reply.text}")
            print(f"[Response time: {latency:.2f} seconds]")
            print(f"[Estimated example cost: ${estimate_cost(reply.input_tokens, reply.output_tokens):.6f}]")
        except ValueError as exc:
            print(f"Input error: {exc}")
        except ProviderError as exc:
            print(f"Provider error: {exc}")
        except Exception as exc:  # Keep unexpected errors visible, not as a traceback.
            print(f"Unexpected error: {type(exc).__name__}: {exc}")


if __name__ == "__main__":
    main()
