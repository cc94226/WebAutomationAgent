import time

from plugin_agent.nodes.WTA.agents.base_agent.agent_util import write_logging_file


async def state_logger(state):
    """
        After a tool is invoked, we want to update the scratchpad so the agent is aware of its previous step
    """
    print('-------------Call Scratchpad-------------')
    start = time.time()

    action_script_list = state.get("action_script_list")
    old = state.get("scratchpad")
    page = state["page"]
    action = state["prediction"]["action"]
    if old:
        txt = old[0].content
        last_line = txt.rsplit("\n", 1)[-1]
    else:
        old = []
        txt = ""
    validation_result = state['validation']['validation_result']
    txt += f"\nPrevious thought: {state['prediction']['thought']}. " + f" Previous action: {action}. "
    old.append(HumanMessage(content=txt))
    if validation_result.lower().strip() != 'yes':
        if action == 'Type':
            # delete the typed text
            type_args = state["prediction"]["args"]
            bbox_id = type_args[0]
            bbox_id = int(float(bbox_id))
            bbox = state["bboxes"][bbox_id]
            x, y = bbox["x"], bbox["y"]
            text_content = type_args[1]
            await page.mouse.click(x, y)
            time.sleep(2)

            select_all = "Meta+A"
            await page.keyboard.press(select_all)
            await page.keyboard.press("Backspace")
            time.sleep(2)
            old.append(HumanMessage(
                content=[
                    {
                        "type": "text",
                        "text": state["validation"]["evidence"],
                    },
                    {"type": "image_url",
                     "image_url": {"url": f"data:image/png;base64,{state['validation']['validation_img']}"}},
                ]
            ))
            validation_str = f"Last action does NOT meet the requirement. You're still in step {state['step_index']} now."
            old.append(HumanMessage(content=validation_str))
        elif action == 'Click' or action == "DoubleClick":
            old.append(
                HumanMessage(
                    content=[
                        {
                            "type": "text",
                            "text": state["validation"]["evidence"],
                        },
                        {"type": "image_url",
                         "image_url": {"url": f"data:image/png;base64,{state['validation']['validation_img']}"}},
                    ]
                ))
            validation_str = f"Last action does NOT meet the requirement. You're still in step {state['step_index']} now."
            old.append(HumanMessage(content=validation_str))
        elif action == 'Hover':
            old.append(HumanMessage(
                content=[
                    {
                        "type": "text",
                        "text": state["validation"]["evidence"],
                    },
                    {"type": "image_url",
                     "image_url": {"url": f"data:image/png;base64,{state['validation']['validation_img']}"}},
                ]
            ))
            validation_str = f"Last action does NOT meet the requirement. You're still in step {state['step_index']} now."
            old.append(HumanMessage(content=validation_str))
    else:
        validation_str = f"Last action meets the requirement. You're in step {state['step_index']} now."
        old.append(HumanMessage(content=validation_str))
        if action == 'Type':
            # delete the typed text
            type_args = state["prediction"]["args"]
            bbox_id = type_args[0]
            bbox_id = int(float(bbox_id))
            bbox = state["bboxes"][bbox_id]
            text_content = type_args[1]
        elif action == 'Click':
            click_args = state["prediction"]["args"]
            bbox_id = click_args[0]
            bbox_id = int(float(bbox_id))
            bbox = state["bboxes"][bbox_id]
        elif action == 'DoubleClick':
            double_click_args = state["prediction"]["args"]
            bbox_id = double_click_args[0]
            bbox_id = int(float(bbox_id))
            bbox = state["bboxes"][bbox_id]
        elif action == 'Select':
            type_args = state["prediction"]["args"]
            bbox_id = type_args[0]
            bbox_id = int(float(bbox_id))
            bbox = state["bboxes"][bbox_id]
            value = type_args[1]
        elif action == 'Hover':
            click_args = state["prediction"]["args"]
            bbox_id = click_args[0]
            bbox_id = int(float(bbox_id))
            bbox = state["bboxes"][bbox_id]
        elif action == 'MultipleClick':
            bbox_id_list = state["prediction"]["args"]
            if len(bbox_id_list) > 0:
                for bbox_id in bbox_id_list:
                    bbox_id = int(float(bbox_id))
                    bbox = state["bboxes"][bbox_id]

    end = time.time()
    length = end - start
    write_logging_file(f"Update Scratchpad Node: {length} seconds\n", state['unique_tag'])

    return {**state, "scratchpad": old, "action_script_list": action_script_list}
