import base64
import csv
import json
import os
import re
from math import ceil

import httpx
import tiktoken
from bs4 import BeautifulSoup
from dotenv import load_dotenv
from langchain.prompts import HumanMessagePromptTemplate
from langchain.prompts import PromptTemplate
from langchain.prompts import SystemMessagePromptTemplate
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.prompts.image import ImagePromptTemplate
from langchain_core.runnables import chain as chain_decorator
from langchain_openai import AzureChatOpenAI
from playwright.async_api import Page
from plugin_agent.nodes.WTA.agents.base_agent.image_util import remove_repeated_img_section

load_dotenv()

AZURE_OPENAI_LLM_MODEL_NAME=os.getenv("AZURE_OPENAI_LLM_MODEL_NAME")
AZURE_OPENAI_ENDPOINT=os.getenv("AZURE_OPENAI_ENDPOINT")
AZURE_OPENAI_API_VERSION=os.getenv("AZURE_OPENAI_API_VERSION")
AZURE_OPENAI_API_KEY=os.getenv("AZURE_OPENAI_API_KEY")
LOG_DIR= "./logging"
viewport_width = 2200
viewport_height = 1500

def cf_llm():
    """
        Get response from GPT 4o by CF.
    """

    print("init cf_llm")
    httpx_client = httpx.AsyncClient(
        http2=True,
        verify=False,
    )


    # llm = AzureChatOpenAI(
    #     model = "gpt-4o",
    #     openai_api_version = AZURE_OPENAI_API_VERSION,
    #     openai_api_key = AZURE_OPENAI_API_KEY,
    #     azure_endpoint = AZURE_OPENAI_ENDPOINT,
    #     temperature = 0,
    #     max_tokens=4096,
    #     http_async_client=httpx_client,
    # )

    llm = OpenAI(
        # 若没有配置环境变量，请用百炼API Key将下行替换为：api_key="sk-xxx",
        api_key="sk-04f96cf0defc46af8d7b4daec05754a1",
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
    )

    print("done cf_llm")

    # llm = AzureChatOpenAI(
    #     model = 'gpt-4o',
    #     openai_api_version = "2024-05-01-preview",
    #     openai_api_key = 'c48fcf1a0557456cb28f157f05a0dc83',
    #     azure_endpoint = 'https://openai-yue.openai.azure.com/',
    #     temperature = 0,
    #     max_tokens=4000,
    # )
    return llm

# def max_height_width(bboxes):
#     max_x1 = 0
#     max_y1 = 0

#     for i in range(0, len(bboxes) - 1):
#         if bboxes[i]['x1'] > max_x1:
#             max_x1 = bboxes[i]['x1']
#         if bboxes[i]['y1'] > max_y1:
#             max_y1 = bboxes[i]['y1']

#     return max_x1, max_y1

@chain_decorator
async def mark_page(page: Page, useRandomColor, isInteractive) -> dict:
    """
        Mark all the interactable elements on the web page by `mark_page.js`.
    """
    # Some javascript we will run on each step
    # to take a screenshot of the page, select the
    # elements to annotate, and add bounding boxes
    print("mark page - 1.0")

    # with open("mark_page.js") as f:
    #     print("Mark the with path")
        # mark_page_script = f.read()

    # if isInteractive:
    #     # include interactable elements and elements whose role is heading
    #     with open("mark_page_only_inter.js") as f:
    #         print("Mark the interactive elements")
    #         mark_page_script = f.read()
    # else:
    #     # include non-interactable elements (text labels)
    #     with open("mark_page_only_noninter.js") as f:
    #         print("Mark the non-interactive elements")
    #         mark_page_script = f.read()


    await page.set_viewport_size({"width": viewport_width, "height": viewport_height})
    print("mark page - 1.1")
    # await page.evaluate(mark_page_script)

    await page.evaluate("""const customCSS = `
    ::-webkit-scrollbar {
        width: 10px;
    }
    ::-webkit-scrollbar-track {
        background: #27272a;
    }
    ::-webkit-scrollbar-thumb {
        background: #888;
        border-radius: 0.375rem;
    }
    ::-webkit-scrollbar-thumb:hover {
        background: #555;
    }
`;
 
const styleTag = document.createElement("style");
styleTag.textContent = customCSS;
document.head.append(styleTag);
 
let labels = [];

function getCssSelector(element) {
  if (element.tagName.toLowerCase() === 'html') {
    return 'html';
  }  
  let str = element.tagName.toLowerCase();
  if (element.id) {
    return str + '#' + element.id;
  }
  if (element.className) {
    // 这里新增类型检查，确保 element.className 是字符串  
    if (typeof element.className === 'string') {  
      str += '.' + element.className.trim().replace(/\s+/g, '.');  
    } 
  }
  const sibling = element.parentNode.children;
  let index = 1;
  for (let i = 0; i < sibling.length; i++) {
    if (sibling[i] === element) {
      return str + ':nth-child(' + index + ')';
    }
    if (sibling[i].tagName === element.tagName) {
      index++;
    }
  }
  return str;
}

function getXPath(element) {
  if (element.id) {
    return `//*[@id="${element.id}"]`;
  }
  if (element === document.body) {
    return '/html/body';
  }
  const ix = Array.from(element.parentNode.children).indexOf(element) + 1;
  return `${getXPath(element.parentNode)}/${element.tagName.toLowerCase()}[${ix}]`;
}

function unmarkPage() {
  // Unmark page logic
  for (const label of labels) {
    document.body.removeChild(label);
  }
  labels = [];
}
 
function mergeElements(elements) {
  let mergedElements = [];
  let textContents = {};
 
  elements.forEach((element) => {
    // let existingBbox = {
    //   left: element.rects[0].left,
    //   top: element.rects[0].top,
    //   right: element.rects[0].right,
    //   bottom: element.rects[0].bottom
    // };
    if (element.rects.length > 1) {
      // element.rects.forEach((bbox) => {
      // existingBbox.left = Math.min(existingBbox.left, bbox.left);
      // existingBbox.top = Math.min(existingBbox.top, bbox.top);
      // existingBbox.right = Math.max(existingBbox.right, bbox.right);
      // existingBbox.bottom = Math.max(existingBbox.bottom, bbox.bottom);})
      element.rects = [element.rects[0]];
      mergedElements.push(element);
    } else {
      mergedElements.push(element);
    }
  });
  return mergedElements;
}
 
function markPage() {
  unmarkPage();
 
  var bodyRect = document.body.getBoundingClientRect();
 
  var items = Array.prototype.slice
    .call(document.querySelectorAll("*"))
    .map(function (element) {
      var vw = Math.max(
        document.documentElement.clientWidth || 0,
        window.innerWidth || 0
      );
      var vh = Math.max(
        document.documentElement.clientHeight || 0,
        window.innerHeight || 0
      );
      var textualContent = element.textContent.trim().replace(/\s{2,}/g, " ");
      var elementType = element.tagName.toLowerCase();
      var ariaLabel = element.getAttribute("aria-label") || "";
      var name = element.getAttribute("name") || "";
      var id = element.getAttribute("id") || "";
      var cls = element.getAttribute("class") || "";
 
      var rects = [...element.getClientRects()]
        .filter((bb) => {
          var center_x = bb.left + bb.width / 2;
          var center_y = bb.top + bb.height / 2;
          var elAtCenter = document.elementFromPoint(center_x, center_y);
 
          return elAtCenter === element || element.contains(elAtCenter);
        })
        .map((bb) => {
          const rect = {
            left: Math.max(0, bb.left),
            top: Math.max(0, bb.top),
            right: Math.min(vw, bb.right),
            bottom: Math.min(vh, bb.bottom),
          };
          return {
            ...rect,
            width: rect.right - rect.left,
            height: rect.bottom - rect.top,
          };
        });
 
      var area = rects.reduce((acc, rect) => acc + rect.width * rect.height, 0);
 
      // Use the helper functions to get selectors  
      const cssSelector = getCssSelector(element);
      const xpath = getXPath(element);

      return {
        element: element,
        include:
          (element.tagName === "INPUT" ||
            element.tagName === "TEXTAREA" ||
            element.tagName === "SELECT" ||
            element.tagName === "BUTTON" ||
            element.tagName === "A" ||
            element.onclick != null ||
            window.getComputedStyle(element).cursor == "pointer" ||
            element.tagName === "IFRAME" ||
            element.getAttribute("role") === "tab" ||
            (element.tagName === "SPAN" &&
              element.ariaLabel === "gw-search-icon") ||
            // element.tagName === "OPTION" ||
            element.tagName === "VIDEO") &&
          element.getAttribute("class") != "gw-shortcutKey",
        area,
        rects,
        text: textualContent,
        type: elementType,
        ariaLabel: ariaLabel,
        name: name,
        id: id,
        cls: cls,
        cssSelector: cssSelector,  
        xpath: xpath
      };
    })
    .filter((item) => item.include && item.area >= 20);
 
  // Only keep inner clickable items
  items = items.filter(
    (x) => !items.some((y) => x.element.contains(y.element) && !(x == y))
  );
 
  let itemWithPartents = items.map((item) => {
    return {
      itemDetail: item,
      parentNode: item.element.parentNode,
    };
  });
 
  // only keep the most outer item among the items with the same content text
  // items = mergeElements(itemWithPartent);

  items = itemWithPartents
 
  // Function to generate random colors
  function getRandomColor() {
    var letters = "0123456789ABCDEF";
    var color = "#";
    for (var i = 0; i < 6; i++) {
      color += letters[Math.floor(Math.random() * 16)];
    }
    return color;
  }
 
  // Lets create a floating border on top of these elements that will always be visible
  items.forEach(function (item, index) {
    item.itemDetail.rects.forEach((bbox) => {
      newElement = document.createElement("div");
      var borderColor = getRandomColor();
      newElement.style.outline = `2px dashed ${borderColor}`;
      newElement.style.position = "fixed";
      newElement.style.left = bbox.left + "px";
      newElement.style.top = bbox.top + "px";
      newElement.style.width = bbox.width + "px";
      newElement.style.height = bbox.height + "px";
      newElement.style.pointerEvents = "none";
      newElement.style.boxSizing = "border-box";
      newElement.style.zIndex = 2147483647;
      // newElement.style.background = `${borderColor}80`;
 
      // Add floating label at the corner
      var label = document.createElement("span");
      label.textContent = index;
      label.style.position = "absolute";
      // These we can tweak if we want
      label.style.top = bbox.height + "px";
      label.style.left = "-15px";
      label.style.background = borderColor;
      // label.style.background = "black";
      label.style.color = "white";
      label.style.padding = "2px 4px";
      label.style.fontSize = "12px";
      label.style.borderRadius = "2px";
      newElement.appendChild(label);
 
      document.body.appendChild(newElement);
      labels.push(newElement);
      // item.element.setAttribute("-ai-label", label.textContent);
    });
  });
  const coordinates = items.flatMap((item) =>
    item.itemDetail.rects.map(({ left, top, width, height }) => ({
      x0: left,
      y0: top,
      x1: left + width,
      y1: top + height,
      x: (left + left + width) / 2,
      y: (top + top + height) / 2,
      type: item.itemDetail.type,
      text: item.itemDetail.text,
      ariaLabel: item.itemDetail.ariaLabel,
      name: item.itemDetail.name,
      id: item.itemDetail.id,
      cls: item.itemDetail.cls,
      cssSelector: item.itemDetail.cssSelector,
      xpath: item.itemDetail.xpath,
      parentNode: item.parentNode.outerHTML,
    }))
  );
  return coordinates;
}
    """)

    print("mark page - 1.2")

    # org_img = await page.screenshot(path="./screenshots/mark_page_loop_org.png", full_page=False)
    org_img = await page.screenshot()
    print("mark page - 2")
    for _ in range(10):
        bboxes = await page.evaluate(f"markPage({str(useRandomColor).lower()})")
        break

    # max_x1 , max_y1 = max_height_width(bboxes)

    # screenshot = await page.screenshot(clip={  
    #                     'x': 0,  
    #                     'y': 0,  
    #                     'width': max_x1,  
    #                     'height': max_y1  
    #                 })

    screenshot = await page.screenshot()
    # Ensure the bboxes don't follow us around
    await page.evaluate("unmarkPage()")

    print("mark page - 3")
    # with open("./markedpage.png", "wb") as fh:
    #     fh.write(base64.b64decode(screenshot))
    # print("mark page - 4")

    # clean_screenshot_data = remove_repeated_img_section(base64.b64encode(screenshot))

    return {
        "org_img": org_img,
        "img": base64.b64encode(screenshot).decode(),
        # "img": clean_screenshot_data,
        "bboxes": bboxes,
    }

async def annotate(state):
    marked_page = await mark_page.with_retry().ainvoke(state["page"], useRandomColor= True, isInteractive= True)
    return {**state, **marked_page}


def format_descriptions(state):
    """
        Format element information for each bbox for normal actions.
        Bounding boxes only include interactable elements.
    """
    labels = []
    for i, bbox in enumerate(state["bboxes"]):
        # text = bbox.get("ariaLabel") or bbox.get("name") or ""
        text = '-'.join(filter(None, [bbox.get("ariaLabel", ""), bbox.get("name", "")]))
        if not text.strip():
            text = bbox["text"]
        el_type = bbox.get("type", "")
        # labels.append(f'{i}: "{text}"')
        labels.append(f'{i}: "{text}", "{el_type}"')  # Add element type
    bbox_descriptions = "\nValid Bounding Boxes:\n" + "\n".join(labels)
    # print("interactive js<<<<<<<<<",bbox_descriptions)
    return {**state, "bbox_descriptions": bbox_descriptions}

def format_descriptions_textlabels(state):
    """
        Format element information for each bbox under assert.
        Bounding boxes only include text labels.
    """
    labels = []
    for i, bbox in enumerate(state["bboxes"]):
        # text = bbox.get("ariaLabel") or bbox.get("name") or ""
        text = '-'.join(filter(None, [bbox.get("ariaLabel", ""), bbox.get("name", "")]))
        if not text.strip():
            text = bbox["text"]
        # el_type = bbox.get("type", "")
        role = bbox.get("role")
        # isInteractiveElement = bbox.get("isInteractiveElement")
        # labels.append(f'{i}: "{text}"')
        labels.append(f'{i}: "{text}", "{role}"')  # Add element role
    bbox_descriptions = "\nValid Bounding Boxes:\n" + "\n".join(labels)
    # print("textlabel js**********", bbox_descriptions)
    return {**state, "bbox_descriptions": bbox_descriptions}


def format_descriptions_validation(bboxes_valid):
    """
        Format element information for each bbox under click validation.
    """
    labels = []
    for i, j in enumerate(bboxes_valid):
        text = '-'.join(filter(None, [j.get("ariaLabel", ""), j.get("name", "")]))
        if not text.strip():
            text = j["text"]
        el_type = j.get("type", "")
        labels.append(f'{i}: "{text}", "{el_type}"')  # Add element type
    validation_bboxes = "\nValid Bounding Boxes for Click Validation:\n" + "\n".join(labels)
    return validation_bboxes

def parse(text: str) -> dict:
    """
        Parse the output of reasoning agent.
    """
    print('reason result', text)
    text = text.strip("```").strip("json")
    text_dict = json.loads(text)
    if "action" not in text_dict:
        return {"action": "retry", "args": f"Could not parse LLM Output: {text}"}
    action_str = text_dict["action"]
    split_output = action_str.split(" ", 1)
    if len(split_output) == 1:
        action, action_input = split_output[0], None
    else:
        action, action_input = split_output
    action = action.strip()
    if action_input is not None:
        action_input = [
            inp.strip().strip("[]") for inp in action_input.strip().split(";")
        ]
    thought = text_dict["thought"]
    return {"action": action, "args": action_input, "thought": thought, "original_text": text}

def create_logging_folder(tag, log_dir = LOG_DIR):
    """
        create logging folder.
    """
    if tag == "" or tag is None:
        tag = "12345"

    log_dir_folder= f'{log_dir}/{tag}'

    if not os.path.exists(log_dir_folder):
        os.makedirs(log_dir_folder)

    screenshot_dir_folder= f'{log_dir}/{tag}/screenshot'
    if not os.path.exists(screenshot_dir_folder):
        os.makedirs(screenshot_dir_folder)

    script_dir_folder= f'{log_dir}/{tag}/playwright_script'
    if not os.path.exists(script_dir_folder):
        os.makedirs(script_dir_folder)

    open(os.path.join(log_dir_folder, f"{tag}_time_original_logging.txt"), 'a').close()
    open(os.path.join(log_dir_folder, f"{tag}_time_summary_logging.txt"), 'a').close()
    open(os.path.join(log_dir_folder, f"{tag}_token_logging.txt"), 'a').close()
    open(os.path.join(log_dir_folder, f"{tag}_err_logging.txt"), 'a').close()

    headers = ["Pass or Fail", "Fail step", "Total Running Time (seconds)", "Retry Count", "Reflection Count", "Min", "Max", "Avg", "Total Input Token", "Total Output Token", "Total All Token"]
    with open(os.path.join(log_dir_folder, f"{tag}_final_logging.csv"), mode='w', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(headers)


def write_logging_file(text, tag, filename='time_original_logging.txt', log_dir = LOG_DIR):
    """
        write loggings into time_original_logging.txt.
    """
    if tag == "" or tag is None:
        tag = "12345"

    log_dir_folder= f'{log_dir}/{tag}'
    with open(os.path.join(log_dir_folder, f"{tag}_{filename}"), "a") as f:
        f.write(text)

def write_err_logging_file(text, tag, filename='err_logging.txt', log_dir = LOG_DIR):
    """
        write loggings into time_original_logging.txt.
    """
    if tag == "" or tag is None:
        tag = "12345"

    log_dir_folder= f'{log_dir}/{tag}'
    with open(os.path.join(log_dir_folder, f"{tag}_{filename}"), "a") as f:
        f.write(text)

def write_summary_logging_file(tag, sourcefile='time_original_logging.txt', targetfile='time_summary_logging.txt', log_dir = LOG_DIR):
    """
        write summary of loggings into time_summary_logging.txt.
    """
    if tag == "" or tag is None:
        tag = "12345"   

    log_dir_folder= f'{log_dir}/{tag}'

    log_dict = {}

    with open(os.path.join(log_dir_folder, f"{tag}_{sourcefile}"), 'r') as file:
        for line in file:
            # Check if line should be skipped
            if line.startswith('All steps finished successfully') or line.startswith('Total running time') or line.startswith('An error occurred'):
                continue

            if ':' not in line:
                continue

            key, value = line.split(':')
            key = key.strip()
            value = value.strip().replace(' seconds', '')
            value = float(value)

            if key in log_dict:
                log_dict[key].append(value)
            else:
                log_dict[key] = [value]

    if len(log_dict) != 0:
        # print('original dictionary',log_dict)

        # Calculate the global min, max, and average values
        all_values = [value for values in log_dict.values() for value in values]
        global_min = min(all_values)
        global_max = max(all_values)
        global_avg = sum(all_values) / len(all_values)

        min_keys = [key for key, values in log_dict.items() if global_min in values]
        max_keys = [key for key, values in log_dict.items() if global_max in values]

        write_logging_file(f"Global min running time of {global_min} seconds is from {min_keys}.\n", tag, targetfile)
        write_logging_file(f"Global max running time of {global_max} seconds is from {max_keys}.\n", tag, targetfile)
        write_logging_file(f"Global avg running time of {global_avg} seconds.\n\n", tag, targetfile)

        # Calculate the local min, max, and average values for every type of node
        combined_log_dict = {}
        for key, values in log_dict.items():
            if 'Agent Node' in key:
                new_key = 'Agent Node'
            elif 'Validation Node' in key:
                new_key = 'Validation Node'
            elif 'Reflector Node' in key:
                new_key = 'Reflector Node'
            else:
                new_key = key

            if new_key in combined_log_dict:
                combined_log_dict[new_key].extend(list(values))
            else:
                combined_log_dict[new_key] = list(values)

        # print('combined dictionary by merging keys',combined_log_dict)

        local_calculations = {}
        for key, values in combined_log_dict.items():
            if values:
                min_value = min(values)
                max_value = max(values)
                avg_value = sum(values) / len(values)
                local_calculations[key] = {'min': min_value, 'max': max_value, 'avg': avg_value}
            else:
                local_calculations[key] = {'min': None, 'max': None, 'avg': None}

        write_logging_file("Below are the detailed metrics of running time for each type of node:\n", tag, targetfile)
        for key, stats in local_calculations.items():
            write_logging_file(f"{key}: Min = {stats['min']}, Max = {stats['max']}, Avg = {stats['avg']}\n", tag, targetfile)

        # Calculate retry and reflector counters
        retry_counter = 0
        for key, values in log_dict.items():
            if key.startswith('Agent Node'):
                retry_counter += (len(values) - 1)

        reflector_counter = 0
        for key, values in log_dict.items():
            if key.startswith('Reflector Node'):
                reflector_counter += len(values)

        write_logging_file(f"\nAgent Node retry counter: {retry_counter}\n", tag, targetfile)
        write_logging_file(f"Reflector Node invoke counter: {reflector_counter}\n", tag, targetfile)

def write_csv_logging_file(tag, status, sourcefile='time_original_logging.txt', tokenfile='token_logging.txt', targetfile='time_summary_logging.txt', log_dir = LOG_DIR):
    if tag == "" or tag is None:
        tag = "12345"    
    
    log_dir_folder= f'{log_dir}/{tag}'
    with open(os.path.join(log_dir_folder, f"{tag}_{sourcefile}"), 'r') as source_file:
        log_source_content = source_file.read()

    with open(os.path.join(log_dir_folder, f"{tag}_{tokenfile}"), 'r') as token_file:
        log_token_content = token_file.read()

    with open(os.path.join(log_dir_folder, f"{tag}_{targetfile}"), 'r') as target_file:
        log_target_content = target_file.read()


    if status == 'Completed':
        pass_or_fail = "Completed"
        fail_step = "NA"
    else:
        pass_or_fail = "Failed with error"
        # calculate fail step
        fail_step = 1
        for line in log_source_content.splitlines():
            if line.startswith("Agent Node at step"):
                step_number = int(line.split()[4].split(":")[0])
                fail_step = max(fail_step, step_number)

    # find total running time
    start_index = log_source_content.find("Total running time:")
    if start_index != -1:
        running_time_line = log_source_content[start_index:].split("\n")[0]
        total_running_time = float(running_time_line.split(":")[1].strip().split(" ")[0])
    else:
        total_running_time = 0

    # find agent retry counter and reflector invoke counter
    agent_retry_index = log_target_content.find("Agent Node retry counter")
    if agent_retry_index != -1:
        agent_retry_line = log_target_content[agent_retry_index:].split("\n")[0]
        agent_retry_counter = int(agent_retry_line.split(":")[1].strip())
    else:
        agent_retry_counter = 0

    reflector_invoke_index = log_target_content.find("Reflector Node invoke counter")
    if reflector_invoke_index != -1:
        reflector_invoke_line = log_target_content[reflector_invoke_index:].split("\n")[0]
        reflector_counter = int(reflector_invoke_line.split(":")[1].strip())
    else:
        reflector_counter = 0

    # find min, max, avg
    min_index = log_target_content.find("Global min running time")
    if min_index != -1:
        min_line = log_target_content[min_index:].split("\n")[0]
        min_value = float(min_line.split(" ")[5])
    else:
        min_value = 0

    max_index = log_target_content.find("Global max running time")
    if max_index != -1:
        max_line = log_target_content[max_index:].split("\n")[0]
        max_value = float(max_line.split(" ")[5])
    else:
        max_value = 0

    avg_index = log_target_content.find("Global avg running time")
    if avg_index != -1:
        avg_line = log_target_content[avg_index:].split("\n")[0]
        avg_value = float(avg_line.split(" ")[5])
    else:
        avg_value = 0

    # calculate tokens
    total_input_tokens = 0
    total_output_tokens = 0
    lines = log_token_content.split('\n')

    # Loop through each line
    for line in lines:
        # Check if the line starts with "Input Tokens"
        if line.startswith('Input Tokens'):
            match = re.search(r'Input Tokens for \w+ at step \d+: (\d+)', line)
            if match:
                total_input_tokens += int(match.group(1))

        # Check if the line starts with "Ouput Tokens" (handling the typo)
        elif line.startswith('Ouput Tokens'):
            match = re.search(r'Ouput Tokens for \w+ at step \d+: (\d+)', line)
            if match:
                total_output_tokens += int(match.group(1))

    total_tokens = total_input_tokens + total_output_tokens

    # write data
    data_row = [pass_or_fail, fail_step, total_running_time, agent_retry_counter, reflector_counter, min_value, max_value, avg_value, total_input_tokens, total_output_tokens, total_tokens]

    with open(os.path.join(log_dir_folder, f"{tag}_final_logging.csv"), mode='a', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(data_row)


def calculate_image_tokens(width = viewport_width, height = viewport_height):
    if width > 2048 or height > 2048:
        aspect_ratio = width / height
        if aspect_ratio > 1:
            width, height = 2048, int(2048 / aspect_ratio)
        else:
            width, height = int(2048 * aspect_ratio), 2048

    if width >= height and height > 768:
        width, height = int((768 / height) * width), 768
    elif height > width and width > 768:
        width, height = 768, int((768 / width) * height)

    tiles_width = ceil(width / 512)
    tiles_height = ceil(height / 512)
    img_tokens = 85 + 170 * (tiles_width * tiles_height)

    return img_tokens

def calculate_text_tokens(input_data, values_dict=None):
    # Initialize the tokenizer for the GPT-4o model: o200k_base
    tokenizer = tiktoken.encoding_for_model("gpt-4o")

    # Check if input_data is a prompt_template or a single string
    if isinstance(input_data, ChatPromptTemplate):
        textual_content = []

        for part in input_data.messages:
            if isinstance(part, SystemMessagePromptTemplate):
                for sub_part in part.prompt:
                    if isinstance(sub_part, PromptTemplate):
                        formatted_template = sub_part.template
                        textual_content.append(formatted_template)
            elif isinstance(part, HumanMessagePromptTemplate):
                for sub_part in part.prompt:
                    if isinstance(sub_part, PromptTemplate):
                        formatted_template = sub_part.template.format(**values_dict)
                        textual_content.append(formatted_template)
                    elif isinstance(sub_part, ImagePromptTemplate):
                        continue  # Skip image prompts

        # Combine all textual parts into a single string
        combined_text = ' '.join(textual_content)
    elif isinstance(input_data, str):
        # If input_data is a single string, use it directly
        combined_text = input_data
    else:
        raise ValueError("Unsupported input type. Expected ChatPromptTemplate or str.")

    # Encode the combined text to get the token count
    tokens = tokenizer.encode(combined_text)
    text_tokens = len(tokens)

    return text_tokens

def calculate_input_img_text_tokens(prompt_template, values_dict):
    text_tokens = calculate_text_tokens(prompt_template, values_dict)
    img_tokens = calculate_image_tokens()
    total_tokens = int(text_tokens) + int(img_tokens)
    return total_tokens

def find_maximum_number_input(input_string):
    # Try to find "END" in any case and its step number
    end_match = re.search(r'Step\s*(\d+).*end', input_string, re.IGNORECASE)
    if end_match:
        return int(end_match.group(1))

    # If "END" is not found, find maximum number after "Step"
    step_matches = re.findall(r'Step\s*(\d+)', input_string, re.IGNORECASE)
    if step_matches:
        return max(map(int, step_matches))

def save_screenshot(img, tag, step_index):
    screenshot_dir_folder= f'{LOG_DIR}/{tag}/screenshot'
    with open(f"{screenshot_dir_folder}/{step_index}_agent.png", "wb") as fh:
        fh.write(base64.b64decode(img))
