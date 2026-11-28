import json
import os

from dotenv import load_dotenv
from google import genai
from playwright.sync_api import sync_playwright

from tools.browser_tools import BrowserTools


# ============================================================
# Environment
# ============================================================

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY is not set in .env")


# ============================================================
# Gemini Client
# ============================================================

client = genai.Client(api_key=api_key)


# ============================================================
# Browser4mula Tool Definitions
# ============================================================

navigate_tool = {
    "type": "function",
    "name": "navigate",
    "description": "Navigate the browser to a specific URL.",
    "parameters": {
        "type": "object",
        "properties": {
            "url": {
                "type": "string",
                "description": "The URL to open."
            }
        },
        "required": ["url"]
    }
}


search_tool = {
    "type": "function",
    "name": "search",
    "description": "Search Google for a given query.",
    "parameters": {
        "type": "object",
        "properties": {
            "query": {
                "type": "string",
                "description": "The search query."
            }
        },
        "required": ["query"]
    }
}

click_tool = {
    "type": "function",
    "name": "click",
    "description": "Click an element on the current webpage using a CSS selector.",
    "parameters": {
        "type": "object",
        "properties": {
            "selector": {
                "type": "string",
                "description": "CSS selector of the element to click."
            }
        },
        "required": ["selector"]
    }
}


type_text_tool = {
    "type": "function",
    "name": "type_text",
    "description": "Type text into an element on the current webpage.",
    "parameters": {
        "type": "object",
        "properties": {
            "selector": {
                "type": "string",
                "description": "CSS selector of the input element."
            },
            "text": {
                "type": "string",
                "description": "Text to enter."
            }
        },
        "required": ["selector", "text"]
    }
}


press_key_tool = {
    "type": "function",
    "name": "press_key",
    "description": "Press a keyboard key on an element.",
    "parameters": {
        "type": "object",
        "properties": {
            "selector": {
                "type": "string",
                "description": "CSS selector of the element."
            },
            "key": {
                "type": "string",
                "description": "Keyboard key to press, for example Enter."
            }
        },
        "required": ["selector", "key"]
    }
}


get_page_content_tool = {
    "type": "function",
    "name": "get_page_content",
    "description": "Read the visible text content of the current webpage.",
    "parameters": {
        "type": "object",
        "properties": {}
    }
}


detect_captcha_tool = {
    "type": "function",
    "name": "detect_captcha",
    "description": "Check whether the current webpage contains a CAPTCHA or human verification challenge.",
    "parameters": {
        "type": "object",
        "properties": {}
    }
}


tools = [
    navigate_tool,
    search_tool,
    click_tool,
    type_text_tool,
    press_key_tool,
    get_page_content_tool,
    detect_captcha_tool
]


# ============================================================
# Main Browser4mula Agent
# ============================================================

def main():

    user_task = input(
        "What should Browser4mula do? "
    )

    with sync_playwright() as p:

        browser = p.chromium.launch(
            headless=False
        )

        browser_tools = BrowserTools(browser)

        print("\n======================================")
        print("        Browser4mula Agent")
        print("======================================")
        print("User task:", user_task)
        print("Agent started...\n")


        # ====================================================
        # Initial Gemini Interaction
        # ====================================================

        interaction = client.interactions.create(
            model="gemini-3.6-flash",
            input=user_task,
            tools=tools
        )


        # ====================================================
        # Agent Loop
        # ====================================================

        while True:

            function_calls = [
                step
                for step in interaction.steps
                if step.type == "function_call"
            ]


            # ------------------------------------------------
            # No tool call = final answer
            # ------------------------------------------------

            if not function_calls:

                print("\n======================================")
                print("Browser4mula:")
                print("======================================")

                print(interaction.output_text)

                break


            function_results = []


            # =================================================
            # Execute Gemini's requested tools
            # =================================================

            for call in function_calls:

                print(
                    f"\n[Gemini] Tool requested: {call.name}"
                )


                # =================================================
                # NAVIGATE
                # =================================================

                if call.name == "navigate":

                    url = call.arguments["url"]

                    print(
                        f"[Browser4mula] Navigating to: {url}"
                    )

                    result = browser_tools.navigate(url)

                    print(
                        "[Tool Result]",
                        result
                    )


                # =================================================
                # SEARCH
                # =================================================

                elif call.name == "search":

                    query = call.arguments["query"]

                    print(
                        f"[Browser4mula] Searching: {query}"
                    )

                    result = browser_tools.search(query)

                    print(
                        "[Tool Result]",
                        result
                    )

                                # =================================================
                # CLICK
                # =================================================

                elif call.name == "click":

                    selector = call.arguments["selector"]

                    print(
                        f"[Browser4mula] Clicking: {selector}"
                    )

                    result = browser_tools.click(selector)

                    print(
                        "[Tool Result]",
                        result
                    )


                # =================================================
                # TYPE TEXT
                # =================================================

                elif call.name == "type_text":

                    selector = call.arguments["selector"]
                    text = call.arguments["text"]

                    print(
                        f"[Browser4mula] Typing into: {selector}"
                    )

                    result = browser_tools.type_text(
                        selector,
                        text
                    )

                    print(
                        "[Tool Result]",
                        result
                    )


                # =================================================
                # PRESS KEY
                # =================================================

                elif call.name == "press_key":

                    selector = call.arguments["selector"]
                    key = call.arguments["key"]

                    print(
                        f"[Browser4mula] Pressing {key} on: {selector}"
                    )

                    result = browser_tools.press_key(
                        selector,
                        key
                    )

                    print(
                        "[Tool Result]",
                        result
                    )

                # =================================================
                # GET PAGE CONTENT
                # =================================================

                elif call.name == "get_page_content":

                    print(
                        "[Browser4mula] Reading webpage..."
                    )

                    result = browser_tools.get_page_content()

                    print(
                        "\n--- PAGE CONTENT PREVIEW ---"
                    )

                    print(
                        result[:3000]
                    )

                    print(
                        "--- END PAGE PREVIEW ---\n"
                    )


                # =================================================
                # CAPTCHA DETECTION
                # =================================================

                elif call.name == "detect_captcha":

                    print(
                        "[Browser4mula] Checking for CAPTCHA..."
                    )

                    captcha_detected = (
                        browser_tools.detect_captcha()
                    )

                    result = str(captcha_detected)

                    print(
                        "[CAPTCHA detected]:",
                        captcha_detected
                    )

                    # -----------------------------------------
                    # Human intervention
                    # -----------------------------------------

                    if captcha_detected:

                        print(
                            "\n======================================"
                        )
                        print(
                            "⚠️ HUMAN VERIFICATION REQUIRED"
                        )
                        print(
                            "======================================"
                        )

                        print(
                            "Please complete the verification "
                            "manually in the browser."
                        )

                        input(
                            "\nPress Enter after completing "
                            "the verification..."
                        )

                        # Check again

                        captcha_after = (
                            browser_tools.detect_captcha()
                        )

                        if captcha_after:

                            result = (
                                "CAPTCHA is still present. "
                                "Human verification has not "
                                "been completed."
                            )

                        else:

                            result = (
                                "CAPTCHA verification completed. "
                                "The webpage is ready."
                            )

                            print(
                                "\n✅ Verification completed."
                            )


                # =================================================
                # UNKNOWN TOOL
                # =================================================

                else:

                    result = (
                        f"Unknown tool: {call.name}"
                    )


                # =================================================
                # Send result back to Gemini
                # =================================================

                function_results.append({

                    "type": "function_result",

                    "name": call.name,

                    "call_id": call.id,

                    "result": [

                        {
                            "type": "text",

                            "text": json.dumps({
                                "result": result
                            })
                        }

                    ]

                })


            # ====================================================
            # Gemini receives tool results
            # ====================================================

            print(
                "\n[Browser4mula] Sending results to Gemini..."
            )


            interaction = client.interactions.create(

                model="gemini-3.6-flash",

                previous_interaction_id=interaction.id,

                input=function_results,

                tools=tools
            )


        # ====================================================
        # Close browser
        # ====================================================

        input(
            "\nPress Enter to close Browser4mula..."
        )

        browser.close()


# ============================================================
# Entry Point
# ============================================================

if __name__ == "__main__":
    main()