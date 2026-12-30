"""Page operations shared by nodriver and its fork zendriver."""

import asyncio
from typing import Any

from arena.connector import Connector


class NodriverPageConnector(Connector):
    """Subclasses implement `launch` (setting `self.browser` with `self._run`) and `close`."""

    browser: Any  # a nodriver-like `Browser`; the library differs per connector

    def __init__(self):
        self.loop = asyncio.new_event_loop()
        asyncio.set_event_loop(self.loop)

    def _run(self, coroutine):
        return self.loop.run_until_complete(coroutine)

    def goto(self, url):
        self.tab = self._run(self.browser.get(url))

    def click(self, selector):
        self._run(self._click(selector))

    async def _click(self, selector):
        await (await self.tab.select(selector)).click()

    def type(self, selector, text):
        self._run(self._type(selector, text))

    async def _type(self, selector, text):
        await (await self.tab.select(selector)).send_keys(text)

    def wait(self, selector=None, seconds=None):
        if selector:
            self._run(self.tab.select(selector))
        elif seconds is not None:
            self._run(asyncio.sleep(seconds))

    def text(self, selector):
        # `text_all` would include the source of scripts.
        return self._run(self._inner_text(selector))

    async def _inner_text(self, selector):
        return await (await self.tab.select(selector)).apply("(element) => element.innerText")

    def html(self):
        return self._run(self.tab.get_content())
