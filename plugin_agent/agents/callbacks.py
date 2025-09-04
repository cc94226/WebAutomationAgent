# ! Callbacks are still work in progress

import logging
from importlib import import_module
from typing import List
from typing import Union

logger = logging.getLogger(__name__)


def import_callback(callback_name: Union[str, List[str], None]):
    mod = "plugin_agent.agents.callbacks"

    if isinstance(callback_name, list):
        callbacks = []
        for t in callback_name:
            callback = getattr(import_module(mod), t)
            callbacks.append(callback)
        return callbacks

    elif isinstance(callback_name, str):
        callback = getattr(import_module(mod), callback_name)
        return [callback]

    else:
        return []


###################################################################################################
# Please write you custom callbacks below this line
