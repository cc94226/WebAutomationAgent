import os
import re, time
import traceback
from typing import Annotated
from typing import Any
from typing import Dict
from typing import List
from pydantic import BaseModel
from playwright.async_api import async_playwright
from plugin_agent.nodes.WTA.node_util import Browser_Util, Browsersocket

LOG_DIR= "./logging"

class PlaywrightStepScript(BaseModel):
    unique_tag: str
    step_index: int
    current_step_prompt: str
    error_flag: bool
    playwright_script_list: List
    # bboxes: Annotated[list]

def append_playwright_script(tag, action, path, func, paras):
    script_dir_folder= f'{LOG_DIR}/{tag}/playwright_script'

    if "DesktopMenuActions" in path or "PolicyFileMenuActions" in path:
        pattern = r'/div\[\d+\]'
        path = re.sub(pattern, '', path)

    if "action" == "@":
        script = "@" + action
    else:
        script = str(action + "##" + path + "##" + func + "##" + paras + "\n")


    script = str(action + "##" + path + "##" + func + "##" + paras + "\n")

    with open(os.path.join(script_dir_folder, "playwright.txt"), "a") as f:
        f.write(script)

def load_script_paras(sessionId):
    script_dir_folder = f'{LOG_DIR}/{sessionId}/playwright_script/playwright.txt'
    with open(script_dir_folder, "r") as f:
        return f.readlines()
    
def rerun_script_logger(sessionId, text):
    rerun_logger = f'{LOG_DIR}/{sessionId}/rerun_log.txt'
    with open(rerun_logger, "w") as f:
        return f.writelines(text)

async def rerun(sessionId, center = "policy"):

    begin_time = time.time()
    try:
        saved_paras = load_script_paras(sessionId)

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

        browser = await playwright.chromium.launch(headless=False, args=args)
        context = await browser.new_context(ignore_https_errors=True)
        print("2, ignore_https_errors=True")
        page = await context.new_page()

        print("3. start go to url")
        url = "https://www.google.com/?safe=active&ssui=on"
            
        await page.goto(url, timeout=60000)
        await page.wait_for_url(url)

        if center in ["policy", "claim", "billing"]:
            await page.locator("[name='Login-LoginScreen-LoginDV-username']").fill("su")
            await page.locator("[name='Login-LoginScreen-LoginDV-password']").fill("gw")
            await page.locator("[aria-label='Log In']").click()
            # time.sleep(5)
        await page.set_viewport_size({"width": 1280, "height": 3000})
        print("4. goto url done")

        for i, line in enumerate(saved_paras):
            print("##########" + str(i) + "##########")

            if "@" == line[0]:
                step = line[1:]
                print(step)
                continue
            else:
                paras = line.split("##")
                paras[3] = paras[3].replace('\n','')
                print(paras)

            if paras[0] == 'click':
                if paras[2] == "wait_for":
                    await page.locator(paras[1]).wait_for()
                    
                elif paras[2] == "click":
                    await page.locator(paras[1]).click()
                else:
                    print("invalid click paras")
                    return "invalid click paras"
            elif paras[0] == "dblclick":
                if paras[2] == "wait_for":
                    
                    await page.locator(paras[1]).wait_for()
                elif paras[2] == "dblclick":
                    await page.locator(paras[1]).dblclick()
                else:
                    print("invalid click paras")
                    return "invalid click paras"
            elif paras[0] == "fill_text":
                if paras[3]:
                    await page.locator(paras[1]).fill(paras[3])
                else:
                    print("empty text to fill")
                    return "empty text to fill"
            elif paras[0] == "select":
                if paras[3]:
                    await page.locator("[name=\'" + paras[1] + "\']").select_option(paras[3])
                else:
                    print("invalid option to select")
                    return "invalid option to select"
            elif paras[0] == "press":
                await page.keyboard.press(paras[3])
            elif paras[0] == "hover":
                await eval(paras[3])
            else:
                print("!!!!UNKNOWN action!!!!!!")
            time.sleep(0.5)

        await browser.close()

        end_time = time.time()
        length_all = end_time - begin_time
        print("YES, rerun successfully done. time cost: " + str(length_all))
        rerun_script_logger(sessionId, "rerun successfully done. time cost: " + str(length_all))
        pass
    except Exception as e:
        await browser.close()
        error_message = f"An error has occurred in rerun:\n {e}"
        print(''.join(traceback.TracebackException.from_exception(e).format()), sessionId)
        rerun_script_logger(sessionId, error_message)
        