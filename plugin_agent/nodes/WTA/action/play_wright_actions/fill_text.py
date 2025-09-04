import base64
import io, os
import time
import platform

from PIL import Image
from PIL import ImageDraw

from plugin_agent.nodes.WTA.agents.base_agent.agent_util import write_logging_file
from plugin_agent.nodes.WTA.agents.base_agent.script_util import append_playwright_script


async def fill_text(state):
    """
        Perform type text action.
        Take screenshot for validation.
    """
    print('-------------Call Fill-------------')
    start = time.time()

    # retrieve arguments
    page = state["page"]
    type_args = state["prediction"]["args"]
    if type_args is None or len(type_args) != 2 or type_args[0] == "[numerical label]":
        return (
            f"Failed to type in element from bounding box labeled as number {type_args}"
        )
    bbox_id = type_args[0]
    bbox_id = int(float(bbox_id))
    
    print("bboxes length: " + str(len(state["bboxes"])) + " and click target index is: " + str(bbox_id))
    if bbox_id > len(state["bboxes"]):
        print("Agent will going to stop with error cause element id is larger than length of bboxex list.\nYOU CAN RERUN THIS TEST CASE AGAIN")
    
    bbox = state["bboxes"][bbox_id]
    x, y = bbox["x"], bbox["y"]
    text_content = type_args[1]

    print("----------cssSelector ----------")
    print(bbox["cssSelector"])
    print(bbox["xpath"])
    # await page.locator(bbox["xpath"]).clear()

    # text_content = await page.locator(bbox["xpath"]).input_value()
    # clear_flag = False
    # if len(text_content) > 0:
    #     clear_flag = True
    #     print(f'The text in the textfield is: {text_content}') 
    # while(clear_flag):
    #     print("loop~~~~~~~~~~~~~~")
    #     await page.keyboard.press("Backspace")
    #     text_content = await page.locator(bbox["xpath"]).input_value()
    #     # 输出获取的文本内容
    #     print(f'The text in the textfield is: {text_content}') 
        
    #     if len(text_content) == 0:  
    #         clear_flag = False

    await page.locator(bbox["xpath"]).fill(text_content)

    # append_playwright_script(state["unique_tag"], f"""await page.locator(\'{bbox["xpath"]}\').fill(\'{text_content}\')\n""")
    append_playwright_script(state["unique_tag"], action="fill_text", path=bbox["xpath"], func="fill", paras=text_content)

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
