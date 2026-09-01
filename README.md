# Browser4mula

An experimental browser automation agent designed to interact with web pages using natural-language instructions.

Browser4mula combines browser automation with an LLM-based agent architecture to perform browser actions such as navigation, searching, clicking, typing, and reading page content.

## Overview

The project explores how an AI agent can control a browser through a set of controlled tools.

```text
User Instruction
      ↓
LLM Agent
      ↓
Tool Selection
      ↓
Browser Automation
      ↓
Web Page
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
* LLM-based tool selection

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
* Google Gemini API
* Chromium
* Python virtual environment

## Project Structure

```text
Browser4mula/
│
├── agent/
│   ├── .venv/
│   ├── agent.py
│   └── tools/
│       └── browser_tools.py
│
├── backend/
│
├── frontend/
│
├── .env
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

Install dependencies:

```bash
pip install playwright
```

Install Chromium:

```bash
playwright install chromium
```

Install the Google GenAI SDK:

```bash
pip install google-genai
```

Configure the Gemini API key:

```text
GEMINI_API_KEY=your_api_key
```

## Basic Test

A basic browser launch test verifies that Playwright can start Chromium successfully.

Expected output:

```text
Browser4mula: Browser launched successfully!
Page title: Google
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
