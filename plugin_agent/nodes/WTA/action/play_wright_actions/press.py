import base64
import io
import time

from PIL import Image
from PIL import ImageDraw

from plugin_agent.nodes.WTA.agents.base_agent.agent_util import write_logging_file
from plugin_agent.nodes.WTA.agents.base_agent.script_util import append_playwright_script


async def press(state):
    """
        Perform press action.
        Take screenshot for validation.
    """
    print('-------------Call Press-------------')
    start = time.time()

    # retrieve arguments
    page = state["page"]

    press_args = state["prediction"]["args"]
    if press_args is None or len(press_args) != 2:
        return f"Failed to press key with arguments {press_args}"
    bbox_id = press_args[0]
    key = press_args[1]
    bbox_id = int(float(bbox_id))
    bbox = state["bboxes"][bbox_id]
    x, y = bbox["x"], bbox["y"]

    # take screenshot for validation
    validation_img = await page.screenshot()
    image = Image.open(io.BytesIO(validation_img))
    draw = ImageDraw.Draw(image)
    draw.rectangle([bbox['x0'] - 2, bbox['y0'] - 2, bbox['x1'] + 2, bbox['y1'] + 2], outline="red", width=3)
    output = io.BytesIO()
    image.save(output, format="PNG")
    validation_img = base64.b64encode(output.getvalue()).decode()

    # Note: for press action, validation should be executed before the actual action since there is no way to undo the press
    # if validation has not been performed, do NOT take action, instead just return screenshot for validation

    await page.keyboard.press(key)
    time.sleep(1)
    append_playwright_script(state["unique_tag"], action="press", path="keyboard", func="press", paras=key)

    end = time.time()
    length = end - start
    write_logging_file(f"Press Node: {length} seconds\n", state['unique_tag'])

    return {"observation": f"Press {key}", "error_flag": False,
            "validation": {"validation_img": validation_img, "validation_bboxes": None}}
