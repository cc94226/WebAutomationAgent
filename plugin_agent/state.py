from typing import Annotated
from typing import Any
from typing import Dict
from typing import Literal
from typing import Sequence
from typing import TypedDict


def keep_last(a: Any, b: Any) -> Any:
    return b


class BaseState(TypedDict):
    messages: Annotated[Sequence[Dict[Literal["human", "ai"], Any]], keep_last]
    current_node: Annotated[str, keep_last]
    step: Annotated[int, keep_last]
    timestamp: Annotated[str, keep_last]
    correlation_id: Annotated[str, keep_last]
    session_id: Annotated[str, keep_last]


###################################################################################################
# Please write you custom state below this line
#
# IMPORTANT: The state must inherit from BaseState
#
# Don't forget to include initial state values in the state_values dictionary


state_values = {
    "custom_field": None,
    "next_node": "",
}


class CustomState(BaseState):
    input: Annotated[str, keep_last]
    scratchpad: Annotated[list, keep_last]
    step_index: Annotated[int, keep_last]
    error_flag: Annotated[bool, keep_last]
    validation: Annotated[Dict, keep_last]
    action_script_list: Annotated[list, keep_last]
    unique_tag: Annotated[str, keep_last]
    page: Annotated[Any, keep_last]
    org_img: Annotated[Any, keep_last]
    img: Annotated[Any, keep_last]
    bboxes: Annotated[list, keep_last]
    prediction: Annotated[Dict, keep_last]
    validation: Annotated[Dict, keep_last]
    reflection: Annotated[Dict, keep_last]
    observation: Annotated[str, keep_last]
    begin_time: Annotated[float, keep_last]
    status: Annotated[str, keep_last]
    blob_url: Annotated[Dict, keep_last]


class CustomRoutingState(BaseState):
    custom_field: Annotated[str, keep_last]
    next_node: Annotated[str, keep_last]
