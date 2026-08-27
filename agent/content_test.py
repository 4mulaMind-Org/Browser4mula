from playwright.sync_api import sync_playwright

from tools.browser_tools import BrowserTools


def main():

    with sync_playwright() as p:

        browser = p.chromium.launch(headless=False)

        browser_tools = BrowserTools(browser)

        # Open Google
        browser_tools.navigate("https://www.google.com")

        print("\nGoogle opened.")

        # Click search box
        result = browser_tools.click(
            'textarea[name="q"]'
        )

        print("\nClick result:")
        print(result)

        # Type search query
        result = browser_tools.type_text(
            'textarea[name="q"]',
            "artificial intelligence"
        )

        print("\nType result:")
        print(result)

        # Press Enter
        result = browser_tools.press_key(
            'textarea[name="q"]',
            "Enter"
        )

        print("\nKey press result:")
        print(result)

        input("\nPress Enter to close Browser4mula...")

        browser.close()


if __name__ == "__main__":
    main()