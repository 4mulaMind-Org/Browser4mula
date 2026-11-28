# Browser4mula

Browser4mula is the local browser-agent component of the 4mulaMind ecosystem. It uses a locally
hosted Ollama model for browser tool selection, the custom 4mulaMind-LLM service for supported
database intents, and the 4mulaQuery API for read-only database access.

## Overview

The agent runs locally and connects the browser, custom NLP service, and database API without
calling a hosted Gemini API from its primary entry point.

```text
Browser4mula (local agent)
      ├── Ollama (local browser-task planning)
      ├── Playwright (local browser)
      └── read-only database tool
             ├── 4mulaMind-LLM (/translate)
             └── 4mulaQuery (/api/agent/search, /api/agent/all)
```

## Features

* Browser launching with Playwright
* Website navigation
* Search interaction
* Clicking page elements
* Text input
* Keyboard actions
* Page content extraction
* CAPTCHA detection
* Local Ollama tool selection (no Gemini API required by the primary agent)
* Read-only natural-language lookup through 4mulaMind-LLM and 4mulaQuery

## Browser Tools

The agent provides browser-level tools including:

```text
navigate
search
click
type_text
press_key
get_page_content
detect_captcha
query_4mulaquery
```

## Example

The agent can perform a workflow such as:

```text
Navigate to Google
        ↓
Find the search box
        ↓
Type:
artificial intelligence
        ↓
Press Enter
        ↓
Read page content
```

## Technology Stack

* Python
* Playwright
* Ollama (local model runtime)
* Chromium
* Python virtual environment

## Project Structure

```text
Browser4mula/
│
├── agent/
│   ├── agent.py
│   ├── local_brain.py
│   ├── agent_gemini_legacy.py
│   └── tools/
│       └── browser_tools.py
├── requirements.txt
└── README.md
```

## Setup

Create a virtual environment:

```bash
python3 -m venv .venv
```

Activate it:

```bash
source .venv/bin/activate
```

Install Python dependencies and Chromium:

```bash
pip install -r requirements.txt
playwright install chromium
```

Install Ollama separately, start its local server, and fetch the default planning model:

```bash
ollama pull llama3
```

The default connections are `http://127.0.0.1:11434` for Ollama,
`http://127.0.0.1:5001` for 4mulaMind-LLM, and `http://127.0.0.1:8080` for 4mulaQuery. Override
them with `OLLAMA_BASE_URL`, `OLLAMA_MODEL`, `NLP_SERVER_URL`, and `FOURMULAQUERY_API_URL`.
Set a strong (at least 32-character) `FOURMULAQUERY_API_TOKEN` locally and configure the same
secret on 4mulaQuery as `FOURMULAQUERY_AGENT_API_TOKEN`. For remote 4mulaMind-LLM access, set
`NLP_SERVER_API_TOKEN` locally and on the LLM service. Remote 4mulaQuery access requires HTTPS.
Keep tokens out of source control.

```text
python -m agent.agent
```

The built-in database tool is read-only. It uses dedicated `/api/agent` endpoints that require a
32-character bearer token on every request.
The general browser planner uses a locally hosted Ollama model; the custom-trained 4mulaMind model
currently handles database intent translation, not general browser planning. `agent_gemini_legacy.py`,
`agent_v1.py`, and `gemini_test.py` are older experiments and still require the optional Google GenAI
SDK and a Gemini key.

Run local validation tests with:

```bash
python -m unittest agent.test_local_brain
```

## Safety

Browser4mula includes CAPTCHA detection to identify pages that require human verification.

The agent should not attempt to bypass CAPTCHA or other human-verification mechanisms.

## Current Status

**Experimental Prototype**

The core browser automation and LLM-agent concepts have been tested.

The project is currently kept as a prototype rather than being developed into a complete browser agent platform.

## Future Possibilities

Potential future development could include:

* Multi-step browser tasks
* Better page understanding
* Structured tool calling
* Session management
* More robust error handling
* Browser state tracking
* Agent memory
* Multi-page workflows

---

Built by **4mulaMind**
