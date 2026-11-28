from playwright.sync_api import Browser, Page
from urllib.parse import urlencode


class BrowserTools:

    def __init__(self, browser: Browser):
        self.browser = browser
        self.page: Page | None = None

    def navigate(self, url: str) -> str:
        """
        Navigate the browser to the given URL.
        """

        if self.page is None:
            self.page = self.browser.new_page()

        self.page.goto(
            url,
            wait_until="domcontentloaded"
        )

        return f"Successfully navigated to {url}"

    def get_page_title(self) -> str:
        """
        Get the title of the current webpage.
        """

        if self.page is None:
            return "No webpage is currently open."

        return self.page.title()

    def search(self, query: str) -> str:
        """
        Search Google for the given query.
        """

        if self.page is None:
            self.page = self.browser.new_page()

        url = f"https://www.google.com/search?{urlencode({'q': query})}"

        self.page.goto(
            url,
            wait_until="domcontentloaded"
        )

        return f"Successfully searched for: {query}"

    def get_page_content(self) -> str:
        """
        Extract readable text from the current webpage.
        """

        if self.page is None:
            return "No webpage is currently open."

        content = self.page.locator("body").inner_text()

        return content[:12000]
    
    def click(self, selector: str) -> str:
      """
      Click an element on the current webpage using a CSS selector.
      """

      if self.page is None:
          return "No webpage is currently open."

      element = self.page.locator(selector)

      if element.count() == 0:
          return f"Element not found: {selector}"

      element.first.click()

      return f"Successfully clicked element: {selector}"

    def type_text(self, selector: str, text: str) -> str:
      """
      Type text into an element on the current webpage.
      """

      if self.page is None:
          return "No webpage is currently open."

      element = self.page.locator(selector)

      if element.count() == 0:
          return f"Element not found: {selector}"

      element.first.fill(text)

      return f"Successfully typed text into: {selector}"

    def press_key(self, selector: str, key: str) -> str:
      """
      Press a keyboard key on an element.
      """

      if self.page is None:
          return "No webpage is currently open."

      element = self.page.locator(selector)

      if element.count() == 0:
          return f"Element not found: {selector}"

      element.first.press(key)

      return f"Successfully pressed {key} on: {selector}"
    

    def detect_captcha(self) -> bool:
        """
        Detect whether the current webpage appears to contain
        a CAPTCHA or human-verification challenge.
        """

        if self.page is None:
            return False

        text = self.page.locator("body").inner_text().lower()

        captcha_keywords = [
            "captcha",
            "verify you are human",
            "unusual traffic",
            "i'm not a robot",
            "verify you're human"
        ]

        return any(
            keyword in text
            for keyword in captcha_keywords
        )