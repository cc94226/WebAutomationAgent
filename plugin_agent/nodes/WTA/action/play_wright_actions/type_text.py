import base64
import io
import time
import platform

from PIL import Image
from PIL import ImageDraw

from plugin_agent.nodes.WTA.agents.base_agent.agent_util import write_logging_file


async def type_text(state):
    """
        Perform type text action.
        Take screenshot for validation.
    """
    print('-------------Call Type-------------')
    start = time.time()

    # retrieve arguments
    page = state["page"]
    type_args = state["prediction"]["args"]
    if type_args is None or len(type_args) != 2:
        return (
            f"Failed to type in element from bounding box labeled as number {type_args}"
        )
    bbox_id = type_args[0]
    bbox_id = int(float(bbox_id))
    bbox = state["bboxes"][bbox_id]
    x, y = bbox["x"], bbox["y"]
    text_content = type_args[1]

    print("----------cssSelector ----------")
    print(bbox["cssSelector"])

    await page.mouse.click(x, y)

    with open("playwright.txt", "a") as f:
        # f.write(f"await page.mouse.click(" + str(x) + "," + str(y) + ")\n")
        f.write(f"""await page.locator(\'{bbox["xpath"]}\').wait_for()\n""")
        f.write(f"""await page.locator(\'{bbox["xpath"]}\').click()\n""")

    time.sleep(1)
    # clear all texts in the target field
    # Check if MacOS
    # select_all = "Meta+A" if platform.system() == "Darwin" else "Control+A"
    # select_all = "Control+A"
    await page.keyboard.press("Meta+A")
    await page.keyboard.press("Backspace")
    # take action
    time.sleep(1)
    await page.keyboard.type(text_content)
    # await page.keyboard.press("Enter")
    time.sleep(1)
    with open("playwright.txt", "a") as f:
        f.write(f"""await page.keyboard.press("Meta+A")\n""")
        f.write(f"""await page.keyboard.press("Backspace")\n""")
        f.write(f"""await page.keyboard.type("{text_content}")\n""")
    # take screenshot for validation
    validation_img = await page.screenshot()
    image = Image.open(io.BytesIO(validation_img))
    draw = ImageDraw.Draw(image)
    draw.rectangle([bbox['x0'] - 2, bbox['y0'] - 2, bbox['x1'] + 2, bbox['y1'] + 2], outline="red", width=3)
    # draw.rectangle([bbox['x0'] - 2, bbox['y0'] - 18, bbox['x0'] + len(draw_text) * 6, bbox['y0'] + 2], fill="blue")
    # draw.text([bbox['x0'], bbox['y0'] - 12], draw_text, font=font, fill='white', align="center")
    output = io.BytesIO()
    image.save(output, format="PNG")
    validation_img = base64.b64encode(output.getvalue()).decode()

    end = time.time()
    length = end - start
    write_logging_file(f"Type Node: {length} seconds\n", state['unique_tag'])

    return {"observation": f"Typed {text_content}", "error_flag": False,
            "validation": {"validation_img": validation_img, "validation_bboxes": None}}
