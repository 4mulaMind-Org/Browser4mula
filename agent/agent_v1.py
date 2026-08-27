import os

from dotenv import load_dotenv
from google import genai
from google.genai import types
from playwright.sync_api import sync_playwright

from tools.browser_tools import BrowserTools


# Load environment variables
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY is not set in .env")


# Create Gemini client
client = genai.Client(api_key=api_key)


# Tool definition
navigate_tool = types.FunctionDeclaration(
    name="navigate",
    description="Navigate the browser to a specific URL.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "url": types.Schema(
                type=types.Type.STRING,
                description="The URL to open in the browser."
            )
        },
        required=["url"],
    ),
)

search_tool = types.FunctionDeclaration(
    name="search",
    description="Search Google for a given query.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "query": types.Schema(
                type=types.Type.STRING,
                description="The search query to search on Google."
            )
        },
        required=["query"],
    ),
)

# Gemini tool
browser_tool = types.Tool(
    function_declarations=[
        navigate_tool,
        search_tool
    ]
)


def main():

    user_task = input("What should Browser4mula do? ")

    with sync_playwright() as p:

        browser = p.chromium.launch(headless=False)

        browser_tools = BrowserTools(browser)

        print("User task:", user_task)
        print("Asking Gemini what to do...")

        response = client.models.generate_content(
            model="gemini-3.6-flash",
            contents=user_task,
            config=types.GenerateContentConfig(
                tools=[browser_tool]
            ),
        )

        # Check whether Gemini requested a tool
        if response.function_calls:

            for function_call in response.function_calls:

                print(
                    f"Gemini requested tool: "
                    f"{function_call.name}"
                )

                if function_call.name == "navigate":

                    url = function_call.args["url"]

                    print(f"Navigating to: {url}")

                    result = browser_tools.navigate(url)

                    print("Tool result:", result)
                    
                elif function_call.name == "search":

                  query = function_call.args["query"]

                  print(f"Searching Google for: {query}")

                  result = browser_tools.search(query)

                  print("Tool result:", result)

        else:

            print("Gemini did not request a tool.")

        input("Press Enter to close Browser4mula...")

        browser.close()


if __name__ == "__main__":
    main()