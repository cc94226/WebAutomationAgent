import multiprocessing
import os.path

import yaml

host = os.environ.get("FLASK_HOST", "0.0.0.0")
port = os.environ.get("FLASK_PORT", "3300")
bind = f"{host}:{port}"

if os.environ.get("FLASK_ENV", "development").lower() in {"development", "dev"}:
    workers = 1
    threads = 1
    worker_class = "sync"
else:
    workers = (multiprocessing.cpu_count() * 2) + 1
    threads = 15
    worker_class = "gthread"

accesslog = None
errorlog = None
capture_output = False

with open(os.path.join(os.path.dirname(__file__), "logging.yml"), "r") as stream:
    logconfig_dict = yaml.safe_load(stream.read())

timeout = 30

preload_app = True

max_requests = 1000
max_requests_jitter = 50
