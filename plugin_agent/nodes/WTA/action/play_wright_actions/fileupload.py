import base64
import io
import time

from PIL import Image

from plugin_agent.nodes.WTA.agents.base_agent.agent_util import write_logging_file


async def fileupload(state):
    """
        Perform press action.
        Take screenshot for validation.
    """
    print('-------------Call fileupload-------------')
    start = time.time()

    # retrieve arguments
    page = state["page"]

    upload_args = state["prediction"]["args"]
    if upload_args is None or len(upload_args) != 2:
        return f"Failed to parse Upload file key with arguments {upload_args}"

    bbox_id = int(float(upload_args[0]))
    bbox = state["bboxes"][bbox_id]
    buttonname = bbox["text"]

    filename = str(upload_args[1])

    # take screenshot for validation
    validation_img = await page.screenshot()
    image = Image.open(io.BytesIO(validation_img))
    output = io.BytesIO()
    image.save(output, format="PNG")
    validation_img = base64.b64encode(output.getvalue()).decode()

    # Note: for press action, validation should be executed before the actual action since there is no way to undo the press
    # if validation has not been performed, do NOT take action, instead just return screenshot for validation

    async with page.expect_file_chooser() as fc_info:
        await page.get_by_text(buttonname).click()
    print("Browse...")
    file_chooser = await fc_info.value
    await file_chooser.set_files("./gw_files/" + filename)
    print("end upload")

    time.sleep(2)

    end = time.time()
    length = end - start
    write_logging_file(f"File Upload Node: {length} seconds\n", state['unique_tag'])

    return {"observation": f"upload file {filename}", "error_flag": False,
            "validation": {"validation_img": validation_img, "validation_bboxes": None}}
