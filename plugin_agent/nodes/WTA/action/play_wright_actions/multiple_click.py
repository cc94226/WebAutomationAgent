import base64
import io
import time

from PIL import Image
from PIL import ImageDraw

from plugin_agent.nodes.WTA.agents.base_agent.agent_util import write_logging_file


async def multiple_click(state):
    """
        Perform multiple click action.
        Take screenshot for validation.
    """
    print('-------------Call Multiple Click-------------')
    start = time.time()

    # retrieve arguments
    page = state["page"]
    bbox_id_list = state["prediction"]["args"]

    if bbox_id_list is None or len(bbox_id_list) == 0:
        validation_img = await page.screenshot()
        validation_img = base64.b64encode(validation_img).decode()
        return {"observation": "No target found", "error_flag": False,
                "validation": {"validation_img": validation_img, "validation_bboxes": None}}

    for bbox_id in bbox_id_list:
        bbox_id = int(float(bbox_id))
        bbox = state["bboxes"][bbox_id]
        x, y = bbox["x"], bbox["y"]
        res = await page.mouse.click(x, y)
        # time.sleep(5)

    # take screenshot for validation
    validation_img = await page.screenshot()
    image = Image.open(io.BytesIO(validation_img))
    draw = ImageDraw.Draw(image)
    for bbox_id in bbox_id_list:
        bbox_id = int(float(bbox_id))
        bbox = state["bboxes"][bbox_id]
        draw.rectangle([bbox['x0'] - 2, bbox['y0'] - 2, bbox['x1'] + 2, bbox['y1'] + 2], outline="red", width=3)

    output = io.BytesIO()
    image.save(output, format="PNG")
    validation_img = base64.b64encode(output.getvalue()).decode()

    end = time.time()
    length = end - start
    write_logging_file(f"MultipleClick Node: {length} seconds\n", state['unique_tag'])


    return {"observation": f"MultipleClick {bbox_id_list}", "error_flag": False,
            "validation": {"validation_img": validation_img, "validation_bboxes": None}}
