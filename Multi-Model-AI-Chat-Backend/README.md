# Week 2 – Multi-Model AI Chat Backend

## Objective
An interactive command-line chat with a strict provider selector, normalized responses, bounded conversation history, input validation, offline tests, simulated streaming, tool dispatch, error classification, and an illustrative usage estimate.

## Architecture

```text
User / CLI
    |
    v
Application server (chat.py)
    |  validates prompt; owns conversation state
    v
Provider adapter (providers.py)
    |------------------------------|
    v                              v
Mock provider                 Gemini API provider
(offline fixtures)            (Google Gen AI SDK)
                                   |
                                   v
                              Gemini service
```

**API key location:** the key is read from the local process environment (`GEMINI_API_KEY`, usually loaded from `.env`). The application/SDK uses it for provider authentication. Never hardcode it or commit `.env`.

## Requirements
- Python 3.10 or newer
- pip
- Optional: a Gemini API key and access to a supported Gemini model

## Setup

### Windows PowerShell
```powershell
cd Multi-Model-AI-Chat-Backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Open `.env` and set your values:
```dotenv
CHAT_PROVIDER=mock
GEMINI_API_KEY=
GEMINI_MODEL=gemini-3.5-flash-lite
```

Keep `CHAT_PROVIDER=mock` for offline mode. For Gemini mode, add your own key and change `CHAT_PROVIDER=gemini`. Verify that `GEMINI_MODEL` is currently available to your account in the official Gemini model documentation before making the real-provider call.

### macOS / Linux
```bash
cd week-02
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Edit `.env` with your local settings as described above.

## Run the application
```bash
python chat.py
```
Type a message and press Enter. Commands:
- `/new` starts a separate empty conversation.
- `/exit` exits cleanly.

Unknown providers, blank prompts, and prompts over 4,000 characters are rejected.

## Run offline regression tests
```bash
python run_tests.py
```
Tests do not require a Gemini key or network access.

## Gemini harmless test
1. Confirm your key is in the local `.env` file and is not committed.
2. Confirm `CHAT_PROVIDER=gemini`.
3. Verify the configured model is supported for your account.
4. Run `python chat.py`.
5. Send a harmless short request such as `Reply with the word hello.`
6. Record mode, model, elapsed time, and result status in `independent_work.md`. Do not record the key or private prompt.

## Usage estimate (hypothetical example prices)
The CLI prints a rough estimate using **example-only** rates of $0.50 per million input tokens and $1.50 per million output tokens. These are not live prices, not a quote, and not a representation of current OpenAI or Google pricing. Provider token counts may be unavailable; in that case the estimate can be zero.

## Test evidence
Run `python run_tests.py`, then fill the `actual_behavior`, `status`, and `notes` columns in `evaluation.csv` with what you actually observed. Do not mark tests as passed before running them. Save screenshots in `screenshots/` if your course requires visual evidence.

## Known limitations
- The Gemini adapter uses a single request per turn; it does not implement live token streaming. Streaming is demonstrated separately with an offline async generator.
- The example cost rates are hypothetical and must not be used for billing decisions.
- Gemini model availability, quotas, SDK behavior, and pricing can vary by account and over time.
- Tool calling is demonstrated with a local allow-list; it is not yet connected to Gemini's native function-calling interface.
- Conversation history is in memory only and is lost when the program exits.

## Submission checklist
- [ ] Source files and sample inputs included
- [ ] `.env` excluded; `.env.example` included
- [ ] Tests executed and actual outcomes recorded in `evaluation.csv`
- [ ] Independent implementation notes completed
- [ ] Gemini test observations recorded if an approved key is available
- [ ] Repository link and working demonstration added to your submission

## References
- OpenAI Python SDK: https://github.com/openai/openai-python
- Google Gen AI SDK: https://github.com/googleapis/python-genai
- Gemini API documentation: https://ai.google.dev/gemini-api/docs
- Python asyncio: https://docs.python.org/3/library/asyncio.html
- OpenAI API pricing: https://openai.com/api/pricing/

The project currently integrates Gemini and mock mode. OpenAI SDK integration is intentionally not enabled in this first iteration.
