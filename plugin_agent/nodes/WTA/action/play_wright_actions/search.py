import base64
import time

from plugin_agent.nodes.WTA.agents.base_agent.agent_util import mark_page
from plugin_agent.nodes.WTA.agents.base_agent.agent_util import write_logging_file


async def search(state):
    """
        Perform click action.
        Take screenshot for validation.
    """
    print('-------------Call Search-------------')
    start = time.time()

    # retrieve arguments
    page = state["page"]
    search_args = state["prediction"]["args"]
    print(search_args)

    search_field = search_args[1]
    search_content = search_args[2]
    print(search_field, search_content)

    if "policy" in search_field.lower():
        print(f"Searching for {search_field}: {search_content}")
        selector = "[id$='TabBar-PolicyTab'] .gw-icon.gw-icon--expand"
        await page.click(selector)
        time.sleep(3)
        await page.click("[id$='TabBar-PolicyTab-PolicyTab_PolicyRetrievalItem']")
        time.sleep(3)
        await page.keyboard.type(search_content)
        time.sleep(3)
        await page.keyboard.press("Enter")
        time.sleep(10)



    if "acc" in search_field.lower():
        print(f"Searching for {search_field}: {search_content}")
        selector = "[id$='TabBar-AccountTab'] .gw-icon.gw-icon--expand"
        await page.click(selector)
        time.sleep(3)
        await page.click("[id$='TabBar-AccountTab-AccountTab_AccountNumberSearchItem']")
        time.sleep(3)
        await page.keyboard.type(search_content)
        time.sleep(3)
        await page.keyboard.press("Enter")
        time.sleep(10)


    if "sub" in search_field.lower():
        print(f"Searching for {search_field}: {search_content}")
        selector = "[id$='TabBar-PolicyTab'] .gw-icon.gw-icon--expand"
        await page.click(selector)
        time.sleep(3)
        await page.click("[id$='TabBar-PolicyTab-PolicyTab_SubmissionNumberSearchItem']")
        time.sleep(3)
        await page.keyboard.type(search_content)
        time.sleep(3)
        await page.keyboard.press("Enter")
        time.sleep(10)


    # take screenshot for validation with bounding boxes
    marked_page = await mark_page.with_retry().ainvoke(page, useRandomColor= False, isInteractive= True)
    validation_img = base64.b64decode(marked_page["img"])

    end = time.time()
    length = end - start
    write_logging_file(f"Search Node: {length} seconds\n", state['unique_tag'])

    return {"observation": f"Search {search_content} in {search_field}", "error_flag": False,
            "validation": {"validation_img": validation_img, "validation_bboxes": None}}
