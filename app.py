import os.path
from logging.config import dictConfig

import yaml

from request.logging import get_request_details_context

with open(os.path.join(os.path.dirname(__file__), "logging.yml"), "r") as stream:
    dictConfig(yaml.safe_load(stream=stream.read()))

import concurrent.futures
import json
import logging
import os
import time
import traceback

import httpx
import yaml
from dotenv import load_dotenv
from flask import Flask
from flask import Response
from flask import request
from flask import send_file
from swagger_ui import api_doc

from celery_worker import execute_workflow_2
from models.request_models import LoadConfigRequiredFields
from models.request_models import StatusRequiredFields
from models.request_models import TriggerRequiredFields
from plugin_agent.graph_builder import GraphBuilder
from plugin_agent.nodes.WTA.agents.base_agent.agent_util import create_logging_folder
from plugin_agent.nodes.WTA.agents.base_agent.agent_util import write_err_logging_file
from plugin_agent.nodes.WTA.agents.base_agent.agent_util import write_logging_file
from plugin_agent.nodes.WTA.agents.base_agent.script_util import rerun

load_dotenv()

logger = logging.getLogger(__name__)


PLUGIN_VERSION = os.getenv("PLUGIN_VERSION", "1.0")
LOG_DIR= "./logging"

app = Flask("Agent Template")

PREFIX = os.environ.get("FLASK_ROUTE_PREFIX")
PLUGIN_DOMAIN = os.environ.get("PLUGIN_DOMAIN") or f"""http://localhost:{os.getenv("FLASK_PORT")}"""
api_doc(
    app,
    config_path="./openapi.yaml",
    url_prefix=f"/service/{PREFIX}/api/doc",
    title="Agents Plugin Template",
)


@app.before_request
def before_request():
    ctx = get_request_details_context()
    ctx.init(request=request)
    logger.info(f"Started processing {request.method} request {request.path}")


@app.after_request
def after_request(response: Response):
    ctx = get_request_details_context()
    ctx.close(status_code=response.status_code)
    logger.info(f"Finished processing {request.method} request {request.path}, status code: {response.status_code}")
    ctx.clear()
    return response


@app.route(f"/service/{PREFIX}/api/{PLUGIN_VERSION}/trigger", methods=["POST"])
async def rawtrigger():
    endpoint_name = "trigger"
    request_body = request.get_json()
    session_id = request_body.get("sessionId")

    # try:

    create_logging_folder(session_id)
    write_logging_file("start rawtrigger2\n", session_id)

    # 当程序执行失败但没有错误信息在终端中输出时，不使用线程模式就可以看到错误信息
    execute_workflow_2(request_body)
    # with concurrent.futures.ThreadPoolExecutor(max_workers=30) as executor:
    #     executor.submit(execute_workflow_2, request_body)

    write_logging_file("in rawtrigger2 FLASK_ENV development done\n", session_id)

    res = {
            "result": "Your request is sent successfully and is being processed",
        }, 200
    return res
    # except Exception as e:

    #     print(f"Exception in rawtrigger2: {''.join(traceback.TracebackException.from_exception(e).format())}")
    #     # with open("./logging/err_logging.txt", "a") as f:
    #     #     f.write("".join(traceback.TracebackException.from_exception(e).format()))
    #     write_err_logging_file(''.join(traceback.TracebackException.from_exception(e).format()), session_id)

    #     return f"Exception in rawtrigger2: {''.join(traceback.TracebackException.from_exception(e).format())}"

@app.route(f"/service/{PREFIX}/api/{PLUGIN_VERSION}/rerun", methods=["POST"])
async def rerun_task():
    request_body = request.get_json()
    sessionId = request_body.get("sessionId")
    center = request_body.get("center")
    
    await rerun(sessionId=sessionId, center=center)

    res = {
            "result": "Task is reruning",
        }, 200
    return res

@app.route(f"/service/{PREFIX}/logging", methods=["POST"])
async def get_logging():
    request_body = request.get_json()
    session_id = request_body.get("session_id")
    with open(f"./logging/{session_id}/{session_id}_time_original_logging.txt") as f:
        text = f.readlines()
        return text


@app.route(f"/service/{PREFIX}/errlogging", methods=["POST"])
async def get_err_logging():
    request_body = request.get_json()
    session_id = request_body.get("session_id")
    with open(f"./logging/{session_id}/{session_id}_err_logging.txt" ) as f:
        text = f.readlines()
        return text


@app.route(f"/service/{PREFIX}/openapi.yaml", methods=["GET"])
def get_openapi():
    file = "openapi.yaml"
    with open(f"./{file}") as f:
        doc = yaml.safe_load(f)
        doc["servers"][0]["url"] = PLUGIN_DOMAIN

        result = yaml.safe_dump(doc)
        return Response(result, status=200, mimetype="text/yaml")


@app.route(f"/service/{PREFIX}/logo.png")
def get_logo():
    return send_file("./logo.png", mimetype="image/png")


@app.route(f"/service/{PREFIX}/mark_page.png")
def get_mark_page():
    return send_file("./screenshots/mark_page_loop.png", mimetype="image/png")


@app.route(f"/service/{PREFIX}/pinggw")
def check_url():
    try:
        response = httpx.get("https://")
        # 检查HTTP状态码是否为200（即请求成功）
        if response.status_code == 200:
            return "Successfully connected to gw"
        else:
            return f"Failed to connect to gw, status code: {response.status_code}"
    except httpx.HTTPError as e:
        return f"An error occurred: {e}"
    

@app.route(f"/service/{PREFIX}/version")
def get_version():
    return "deploy test v1.2 blob key"


if __name__ == "__main__":
    host = os.environ.get("FLASK_HOST", "0.0.0.0")
    port = int(os.environ.get("FLASK_PORT", "3300"))
    debug = os.environ.get("FLASK_ENV") == "development"

    app.run(host=host, port=port, debug=debug)
