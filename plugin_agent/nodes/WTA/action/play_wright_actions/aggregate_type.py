import base64
import io
import time

from PIL import Image
from PIL import ImageDraw

from plugin_agent.nodes.WTA.agents.base_agent.agent_util import write_logging_file


async def aggregate_type(state):
    """
        Perform combination of Type and Select actions.
        Take screenshot for validation.
    """
    print('-------------Call Aggregate Type-------------')
    start = time.time()

    # retrieve arguments
    page = state["page"]
    action_list = state["prediction"]["args"]

    if action_list is None or len(action_list) == 0:
        validation_img = await page.screenshot()
        validation_img = base64.b64encode(validation_img).decode()
        return {"observation": "No target found", "error_flag": False,
                "validation": {"validation_img": validation_img, "validation_bboxes": None}}

    bbox_id_list = []

    for action in action_list:
        action = action.strip()
        print("----", action, "----")

        if action.startswith('Type') or action.startswith('type'):
            print("----call type----")
            action = action.split(' ', 2)
            bbox_id = int(float(action[1].strip()))
            text_content = action[2].strip()
            bbox = state["bboxes"][bbox_id]
            print(f"select item: {bbox_id}, {bbox}")
            x, y = bbox["x"], bbox["y"]
            await page.mouse.click(x, y)
            time.sleep(1)
            select_all = "Meta+A"
            await page.keyboard.press(select_all)
            await page.keyboard.press("Backspace")
            time.sleep(1)
            await page.keyboard.type(text_content)
            time.sleep(1)
            bbox_id_list.append(bbox_id)

        else:
            print("----Error in the aggregate type tool----")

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
    write_logging_file(f"AggregateType Node: {length} seconds\n", state['unique_tag'])


    return {"observation": f"AggregateType {bbox_id_list}", "error_flag": False,
            "validation": {"validation_img": validation_img, "validation_bboxes": None}}
