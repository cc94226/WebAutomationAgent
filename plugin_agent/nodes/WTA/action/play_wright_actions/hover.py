import base64
import io
import time

from PIL import Image
from PIL import ImageDraw

from plugin_agent.nodes.WTA.agents.base_agent.agent_util import write_logging_file


async def hover(state):
    """
        Perform hover action over a field.
        Take screenshot for validation.
    """
    print('-------------Call Hover-------------')
    start = time.time()

    # retrieve arguments
    page = state["page"]
    hover_args = state["prediction"]["args"]
    if hover_args is None or len(hover_args) != 1:
        return f"Failed to hover bounding box labeled as number {hover_args}"
    bbox_id = hover_args[0]
    bbox_id = int(bbox_id)
    bbox = state["bboxes"][bbox_id]
    x, y = bbox["x"], bbox["y"]
    name = bbox["name"]
    aria_label = bbox["ariaLabel"]
    id = bbox["id"]
    action_str = "page"
    # take action
    if aria_label:
        action_str += f'.locator("[aria-label=\'{aria_label}\']")'
    if name:
        action_str += f'.locator("[name=\'{name}\']")'
    if id:
        action_str += f'.locator("[id=\'{id}\']")'
    action_str += ".hover()"
    await eval(action_str)
    time.sleep(3)
    # take screenshot for validation
    validation_img = await page.screenshot()
    image = Image.open(io.BytesIO(validation_img))
    draw = ImageDraw.Draw(image)
    draw.rectangle([bbox['x0'] - 2, bbox['y0'] - 2, bbox['x1'] + 2, bbox['y1'] + 2], outline="red", width=3)
    output = io.BytesIO()
    image.save(output, format="PNG")
    validation_img = base64.b64encode(output.getvalue()).decode()

    end = time.time()
    length = end - start
    write_logging_file(f"Hover Node: {length} seconds\n", state['unique_tag'])

    return {"observation": f"Hovered over {bbox_id}", "error_flag": False,
            "validation": {"validation_img": validation_img, "validation_bboxes": None}}
