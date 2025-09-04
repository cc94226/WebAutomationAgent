import logging
from contextvars import ContextVar
from datetime import datetime
from datetime import timedelta
from datetime import timezone
from functools import lru_cache
from typing import Any

import flask
from anticrlf import SubstitutionMap
from json_log_formatter import VerboseJSONFormatter


class RequestDetailsContext:
    def __init__(self) -> None:
        self.correlation_id = ContextVar("correlationId", default=None)
        self.session_id = ContextVar("sessionId", default=None)
        self.method = ContextVar("method", default=None)
        self.path = ContextVar("path", default=None)
        self.start_time = ContextVar("startTime", default=None)
        self.end_time = ContextVar("endTime", default=None)
        self.status_code = ContextVar("statusCode", default=None)

    def clear(self) -> None:
        self.correlation_id.set(None)
        self.session_id.set(None)
        self.method.set(None)
        self.path.set(None)
        self.start_time.set(None)
        self.end_time.set(None)
        self.status_code.set(None)

    def init(self, request: flask.Request) -> None:
        correlation_id = request.headers.get("X-CORRELATION-ID", default=None)
        session_id = request.headers.get("X-SESSION-ID", default=None)
        if request.is_json:
            body: dict[str, Any] = request.json
            if not correlation_id:
                correlation_id = body.get("correlationId")
            if not session_id:
                session_id = body.get("sessionId")
        self.correlation_id.set(correlation_id)
        self.session_id.set(session_id)
        self.method.set(request.method)
        self.path.set(request.path)
        self.start_time.set(datetime.now(timezone.utc))
        self.end_time.set(None)
        self.status_code.set(None)

    def close(self, status_code: int) -> None:
        self.end_time.set(datetime.now(timezone.utc))
        self.status_code.set(status_code)


@lru_cache(maxsize=1)
def get_request_details_context() -> RequestDetailsContext:
    return RequestDetailsContext()


class AttachRequestDetailsLoggingFilter(logging.Filter):
    def __init__(self):
        super().__init__()

    def filter(self, record: logging.LogRecord) -> bool:
        attrs = self._process()
        # for attr_name, attr_value in attrs.items():
        #     setattr(record, attr_name, attr_value)
        return True

    @classmethod
    def _process(cls) -> dict[str, str]:
        attrs = cls._process_request() | cls._process_elapsed_time()
        return { key: str(value) for key, value in attrs.items() if value is not None }

    @classmethod
    def _process_request(cls) -> dict[str, str | None]:
        ctx = get_request_details_context()
        return {
            "correlationId": ctx.correlation_id.get(),
            "sessionId": ctx.session_id.get(),
            "statusCode": ctx.status_code.get()
        }

    @classmethod
    def _process_elapsed_time(cls) -> dict[str, str]:
        ctx: RequestDetailsContext = get_request_details_context()
        start_time: datetime | None= ctx.start_time.get()
        end_time: datetime | None = ctx.end_time.get()
        if start_time and end_time:
            time_elapsed: timedelta = end_time - start_time
            return {
                "ElapsedMilliseconds": f"{time_elapsed.total_seconds() * 1000:.2f}"
            }
        return {}


class HideRequestByPathLoggingFilter(logging.Filter):
    def __init__(self, path: str, method: str) -> None:
        super().__init__()
        self._path = path.lower().strip()
        self._method = method.upper().strip()
        assert self._path, "Path cannot be empty"
        assert self._method in {"GET", "POST", "PATCH", "PUT", "DELETE"}, "Method should be one of GET, POST, PATCH, PUT or DELETE"

    def filter(self, record: logging.LogRecord) -> bool:
        ctx = get_request_details_context()
        method: str | None = ctx.method.get()
        path: str | None = ctx.path.get()
        if method and path:
            path = path.lower().strip()
            method = method.upper().strip()
            return method != self._method or not path.endswith(self._path)
        return True


class AntiCRLFJSONFormatter(VerboseJSONFormatter):
    def __init__(self) -> None:
        super(self.__class__, self).__init__()
        self.replacements = SubstitutionMap()

    def format(self, record):
        formatted_message = super(self.__class__, self).format(record)
        for repl in self.replacements:
            formatted_message = formatted_message.replace(repl, self.replacements[repl])
        return formatted_message
