def construct_message(message: dict[str, str]) -> dict[str, str]:
    attribute = {
        "Endpoint": message.get("endpoint", ""),
        "Step": message.get("step", ""),
        "Status": message.get("status", ""),
        "Error": message.get("error", ""),
        "SessionID": message.get("session_id", ""),
        "Info": message.get("info", ""),
        "CorrelationID": message.get("correlation_id", ""),
    }
    return {key: value for key, value in attribute.items() if value}
