"""Stock PyDoll. Docker requires `--no-sandbox`."""

import asyncio
from importlib.metadata import version

from pydoll.browser.chromium import Chrome
from pydoll.browser.options import ChromiumOptions

from arena.connector import Connector

EXECUTABLES = {"chrome": "/usr/bin/google-chrome", "chromium": "/usr/bin/chromium"}


class Pydoll(Connector):
    name = "pydoll"

    def __init__(self):
        self.loop = asyncio.new_event_loop()
        asyncio.set_event_loop(self.loop)

    def _run(self, coroutine):
        return self.loop.run_until_complete(coroutine)

    def library_version(self):
        return version("pydoll-python")

    def launch(self, headless, browser):
        options = ChromiumOptions()
        options.binary_location = EXECUTABLES[browser]
        options.add_argument("--no-sandbox")
        options.headless = headless
        self.browser = Chrome(options=options)
        self.tab = self._run(self.browser.start())
        return {"browser_version": self._run(self.browser.get_version())["product"].split("/")[-1]}

    def goto(self, url):
        self._run(self.tab.go_to(url))

    async def _find(self, selector):
        return await self.tab.query(selector, timeout=30)

    def click(self, selector):
        self._run(self._click(selector))

    async def _click(self, selector):
        await (await self._find(selector)).click()

    def type(self, selector, text):
        self._run(self._type(selector, text))

    async def _type(self, selector, text):
        await (await self._find(selector)).type_text(text)

    def wait(self, selector=None, seconds=None):
        if selector:
            self._run(self._find(selector))
        elif seconds is not None:
            self._run(asyncio.sleep(seconds))

    def text(self, selector):
        return self._run(self._text(selector))

    async def _text(self, selector):
        # The visible text, as every connector returns it: `element.text` joins all text nodes, hidden ones too.
        element = await self._find(selector)
        response = await element.execute_script("return this.innerText", return_by_value=True)
        return response["result"]["result"]["value"]

    def html(self):
        return self._run(self._html())

    async def _html(self):
        return await self.tab.page_source()

    def close(self):
        self._run(self.browser.stop())


Pydoll().serve()
