# Independent implementation record

Fill this in as you complete and understand the lab.

## Architecture
- CLI application (`chat.py`) accepts user input.
- Provider adapter (`providers.py`) connects the application to mock or Gemini.
- The API key is held by the local application environment and sent to the provider over HTTPS by the SDK. It is not stored in source code.
- Conversation state is maintained locally by independent `Conversation` objects.

## Implementation sequence
1. Client / application / provider boundary: see `README.md` architecture section.
2. Authentication: `.env.example`, `GeminiProvider`, and missing-key validation.
3. Provider selector: `create_provider()` accepts only `mock` and `gemini`.
4. Prompt and response handling: `validate_prompt()` and `MockProvider`.
5. Conversation management: `Conversation` class and isolation tests.
6. Streaming: `streaming.py` async generator and interruption test.
7. Function calling: allow-listed dispatcher in `tool_dispatcher.py`.
8. Errors and cost: `classify_provider_error()` and `cost_estimator.py`.

## Real-provider observation

## Real-provider observation

- Execution mode: Gemini
- Model name: Use the exact model configured in .env
- Observed latency: 4.16 seconds
- Result status: Success
- Prompt category: Harmless greeting test
- Notes: Successfully received a response from Gemini API.


