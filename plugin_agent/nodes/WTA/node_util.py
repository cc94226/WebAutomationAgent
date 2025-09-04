import asyncio
import os.path
import sys
import time

from playwright.async_api import async_playwright

if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

class Browsersocket:
    _instance = None
    _config_initialized = False

    def __new__(cls, *args, **kwargs):
        if not cls._instance:
            cls._instance = super(Browsersocket, cls).__new__(cls, *args, **kwargs)
        return cls._instance

    async def __aenter__(self):
        if not self._config_initialized:
            playwright = await async_playwright().start()
            print("1. start async_playwright")
            args = [
                "--no-sandbox",
                "--disable-setuid-sandbox",
                "--disable-dev-shm-usage",
                # '--disable-accelerated-2d-canvas',
                "--disable-gpu",
                "--window-size=1920,1080",
            ]

            self.browser = await playwright.chromium.launch(headless=False, args=args)
            self.context = await self.browser.new_context(ignore_https_errors=True)
            print("2, ignore_https_errors=True")
            self.page = await self.context.new_page()

            self._config_initialized = True

        return self

    async def __aset_type__(self, node_type: str = "search"):
        self.node_type = node_type
        print("3. start go to url")
    
        # url = "https://www.google.com/?safe=active&ssui=on"
        url = 'https://www.baidu.com/?tn=68018901_16_pg'

        _ = await self.page.goto(url, timeout=60000)
        await self.page.wait_for_url(url)
        # await self.page.screenshot(path="./screenshots/dockertest_login.png", full_page=True)

        if node_type in ["policy", "claim", "billing"]:
            await self.page.locator("[name='Login-LoginScreen-LoginDV-username']").fill("su")
            await self.page.locator("[name='Login-LoginScreen-LoginDV-password']").fill("gw")
            await self.page.locator("[aria-label='Log In']").click()
            time.sleep(5)
        await self.page.set_viewport_size({"width": 1280, "height": 3000})
        print("4. goto url done")

    async def __aexit__(self, *args, **kwargs):
        pass

    async def __get_page__(self):
        # await self.page.get_by_role("button").get_by_text("Actions").click()
        return self.page

    async def __reset_state__(self):
        await self.browser.close()
        self._instance = None
        self._config_initialized = False
        self.page = None
        self.context = None

        return self


class Browser_Util:
    _instance = None
    _config_initialized = False

    def __init__(self):
        if not self._config_initialized:
            self.browsersocket = Browsersocket()
            self.loop = asyncio.new_event_loop()
            print("loop 1", self.loop)
            asyncio.set_event_loop(self.loop)
            self._config_initialized = True
            self.page = self.loop.run_until_complete(self.__async_set_page())

    def __new__(cls, *args, **kwargs):
        if not cls._instance:
            cls._instance = super(Browser_Util, cls).__new__(cls)
        return cls._instance

    def set_page(self):
        self.page = self.loop.run_until_complete(self.__async_set_page())

    async def __async_set_page(self):
        async with self.browsersocket as echo:
            return await echo.__aenter__()

    def set_type(self, node_type: str):
        asyncio.set_event_loop(self.loop)
        print("loop type", self.loop)
        self.loop.run_until_complete(self.__async_set_type(node_type))

    async def __async_set_type(self, node_type: str):
        async with self.browsersocket as echo:
            return await echo.__aset_type__(node_type)

    def get_page(self):
        asyncio.set_event_loop(self.loop)
        print("loop get_page", self.loop)
        return self.loop.run_until_complete(self.__async_get_page())

    async def __async_get_page(self):
        async with self.browsersocket as echo:
            return await echo.__get_page__()

    def reset_state(self):
        return self.loop.run_until_complete(self.__async_reset_state())

    async def __async_reset_state(self):
        async with self.browsersocket as echo:
            return await echo.__reset_state__()

    def get_loop(self):
        return self.loop


# try:
#     BROWSER_FUNC = Browser_Util()
# except Exception as e:
#         logger.warning(f"Exception in BROWSER_FUNC: {''.join(traceback.TracebackException.from_exception(e).format())}")
#         write_err_logging_file(f"Exception in BROWSER_FUNC: {''.join(traceback.TracebackException.from_exception(e).format())}")
