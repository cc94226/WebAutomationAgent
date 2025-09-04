import base64
import io
import time

from PIL import Image
from PIL import ImageDraw

from plugin_agent.nodes.WTA.agents.base_agent.agent_util import (
    format_descriptions_validation,
)
from plugin_agent.nodes.WTA.agents.base_agent.agent_util import mark_page
from plugin_agent.nodes.WTA.agents.base_agent.agent_util import write_logging_file
from plugin_agent.nodes.WTA.agents.base_agent.script_util import append_playwright_script

async def click(state):
    """
        Perform click action.
        Take screenshot for validation.
    """
    print('-------------Call Click-------------')
    start = time.time()

    # retrieve arguments
    page = state["page"]
    click_args = state["prediction"]["args"]
    if click_args is None or len(click_args) != 1:
        return f"Failed to click bounding box labeled as number {click_args}"
    bbox_id = click_args[0]
    bbox_id = int(float(bbox_id))
    print("bboxes length: " + str(len(state["bboxes"])) + " and click target index is: " + str(bbox_id))
    if bbox_id > len(state["bboxes"]):
        print("Agent will going to stop with error cause element id is larger than length of bboxex list.\nYOU CAN RERUN THIS TEST CASE AGAIN")
    bbox = state["bboxes"][bbox_id]
    x, y = bbox["x"], bbox["y"]

    print("----------cssSelector ----------")
    print(bbox["cssSelector"])

    # take screenshot for validation with bounding boxes
    marked_page = await mark_page.with_retry().ainvoke(page, useRandomColor= False, isInteractive= True)
    bboxes_valid = marked_page["bboxes"]
    validation_img = base64.b64decode(marked_page["img"])
    validation_bboxes = format_descriptions_validation(bboxes_valid)

    # Draw RED bounding box on the screenshot
    image = Image.open(io.BytesIO(validation_img))
    draw = ImageDraw.Draw(image)
    draw.rectangle([bbox['x0'] - 2, bbox['y0'] - 2, bbox['x1'] + 2, bbox['y1'] + 2], outline="red", width=3)
    output = io.BytesIO()
    image.save(output, format="PNG")
    validation_img = base64.b64encode(output.getvalue()).decode()
    # Note: for click action, validation should be executed before the actual action since there is no way to undo the click
    # if validation has not been performed, do NOT take action, instead just return screenshot for validation
    if state["prediction"]['validation_flag']:
        res = await page.mouse.click(x, y)
        # await page.locator(bbox["xpath"]).wait_for()
        # await page.locator(bbox["xpath"]).click()

        # append_playwright_script(state["unique_tag"], f"""await page.locator(\'{bbox["xpath"]}\').wait_for()""")
        append_playwright_script(state["unique_tag"], action="click" ,path=bbox["xpath"], func="wait_for", paras='')
        # append_playwright_script(state["unique_tag"], f"""await page.locator(\'{bbox["xpath"]}\').click()""")
        append_playwright_script(state["unique_tag"], action="click" ,path=bbox["xpath"], func="click", paras='')

        time.sleep(1)

        end = time.time()
        length = end - start
        write_logging_file(f"Click Node: {length} seconds\n", state['unique_tag'])

        return state
    else:
        end = time.time()
        length = end - start
        write_logging_file(f"Click Node: {length} seconds\n", state['unique_tag'])

        return {"observation": f"Clicked {bbox_id}", "error_flag": False,
                "validation": {"validation_img": validation_img, "validation_bboxes": validation_bboxes}}
