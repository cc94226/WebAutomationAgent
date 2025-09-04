import base64
import io
import time

from PIL import Image
from PIL import ImageDraw

from plugin_agent.nodes.WTA.agents.base_agent.agent_util import write_logging_file


async def click_n_dialog(state):
    """
        Perform press action.
        Take screenshot for validation.
    """
    print('-------------Call click and dialog-------------')
    start = time.time()

    # retrieve arguments
    page = state["page"]
    print(0)
    dialog_args = state["prediction"]["args"]
    print(dialog_args)
    if dialog_args is None or len(dialog_args) != 1:
        return f"Failed to press key with arguments {dialog_args}"

    print(1)
    bbox_id = dialog_args[0]

    bbox_id = int(float(bbox_id))
    bbox = state["bboxes"][bbox_id]
    x, y = bbox["x"], bbox["y"]

    # take screenshot for validation
    print(2)
    validation_img = await page.screenshot()
    image = Image.open(io.BytesIO(validation_img))
    draw = ImageDraw.Draw(image)
    draw.rectangle([bbox['x0'] - 2, bbox['y0'] - 2, bbox['x1'] + 2, bbox['y1'] + 2], outline="red", width=3)
    output = io.BytesIO()
    image.save(output, format="PNG")
    validation_img = base64.b64encode(output.getvalue()).decode()

    # Note: for press action, validation should be executed before the actual action since there is no way to undo the press
    # if validation has not been performed, do NOT take action, instead just return screenshot for validation

    try:
        await page.mouse.click(x, y)
        page.on("dialog", lambda dialog: dialog.accept())
        await page.mouse.click(x, y)
        page.on("dialog", lambda dialog: dialog.accept())
    except:
        print("ex")
        await page.mouse.click(x, y)
        page.on("dialog", lambda dialog: dialog.accept())

    time.sleep(5)
    print(3)
    end = time.time()
    length = end - start
    write_logging_file(f"Press Node: {length} seconds\n", state['unique_tag'])

    return {"observation": f"click_n_dialog", "error_flag": False,
            "validation": {"validation_img": validation_img, "validation_bboxes": None}}
