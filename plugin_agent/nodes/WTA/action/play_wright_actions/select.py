import base64
import io, os
import time

from bs4 import BeautifulSoup
from PIL import Image
from PIL import ImageDraw

from plugin_agent.nodes.WTA.agents.base_agent.agent_util import write_logging_file
from plugin_agent.nodes.WTA.agents.base_agent.script_util import append_playwright_script

async def select(state):
    """
        Perform select action from dropdown field.
        Take screenshot for validation.
    """
    print('-------------Call Select-------------')
    start = time.time()

    # retrieve arguments
    page = state["page"]
    select_args = state["prediction"]["args"]
    if select_args is None or len(select_args) != 2:
        return (
            f"Failed to select from dropdown ounding box labeled as number {select_args}"
        )
    bbox_id = select_args[0]
    bbox_id = int(float(bbox_id))
    bbox = state["bboxes"][bbox_id]
    print("bbox element:", bbox)

    x, y = bbox["x"], bbox["y"]
    name = bbox["name"]
    value = select_args[1]
    print("expected select value:", value)

    print("select xpath")
    print(bbox["xpath"])
    print(bbox["cssSelector"])

    parentNode = bbox["parentNode"]
    soup = BeautifulSoup(parentNode, 'html.parser')
    option_texts = [option.text for option in soup.find_all('option')]
    print("available option_texts:", option_texts)

    # Check if value is in the available options
    if value not in option_texts:
        value = value.capitalize()
        if value not in option_texts:
            error_message = f"Error in Select action. Value '{value}' is not in the available options: {option_texts}"
            raise Exception(error_message)

    # take action
    await page.locator(f"[name='{name}']").select_option(value)
    time.sleep(2)

    playwright_command = {}

    # append_playwright_script(state["unique_tag"], f"""await page.locator("[name='{name}']").select_option('{value}')\n""")
    append_playwright_script(state["unique_tag"], action="select", path=name, func="select_option", paras=value)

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
    write_logging_file(f"Select Node: {length} seconds\n", state['unique_tag'])

    return {"observation": f"Selected {value} from dropdown list", "error_flag": False,
            "validation": {"validation_img": validation_img, "validation_bboxes": None}}
