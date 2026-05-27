"""
API pattern extractor implementation is intentionally grouped by future module boundary.

Current file boundaries:
- Public entry: detect_api_patterns_in_text
- Frontend detector area: axios, fetch, request wrapper, $http
- Mock detector area: mock adapter, MSW, Mock.js
- Backend detector area: Node.js, Python, ASP.NET
- Shared helpers: method/path/context extraction

Future split map:
- _detect_multiline_frontend_calls, _detect_frontend_calls -> detectors/frontend.py
- _detect_mock_definitions -> detectors/mock.py
- Express branch of _detect_backend_routes -> detectors/node.py
- Python branch and context helpers -> detectors/python.py
- ASP.NET branch of _detect_backend_routes -> detectors/aspnet.py
"""

from pathlib import Path

from api_analyzer.extractors.rules import (
    ASPNET_HTTP_ATTRIBUTE_PATTERN,
    ASPNET_ROUTE_ATTRIBUTE_PATTERN,
    AXIOS_DIRECT_CALL_PATTERN,
    AXIOS_INSTANCE_CONFIG_PATTERN,
    AXIOS_METHOD_CALL_PATTERN,
    EXPRESS_ROUTE_PATTERN,
    FETCH_CALL_PATTERN,
    FLASK_METHODS_PATTERN,
    METHOD_PROPERTY_PATTERN,
    MOCK_ADAPTER_PATTERN,
    MOCK_METHOD_MAP,
    MOCKJS_PATTERN,
    MSW_ROUTE_PATTERN,
    PYTHON_ROUTE_DECORATOR_PATTERN,
    URL_PROPERTY_PATTERN,
    WRAPPER_METHOD_CALL_PATTERN,
)
from api_analyzer.extractors.types import DetectedApiPattern


# Public entry point.
def detect_api_patterns_in_text(content: str, file_path: Path) -> list[DetectedApiPattern]:
    patterns: list[DetectedApiPattern] = []
    framework_context = _detect_python_framework_context(content)
    file_path_text = str(file_path)

    patterns.extend(_detect_multiline_frontend_calls(content, file_path_text))

    for line_number, line in enumerate(content.splitlines(), start=1):
        patterns.extend(_detect_frontend_calls(line, file_path_text, line_number))
        patterns.extend(_detect_mock_definitions(line, file_path_text, line_number))
        patterns.extend(_detect_backend_routes(line, file_path_text, line_number, framework_context))

    return patterns


# Frontend detector area.
def _detect_multiline_frontend_calls(content: str, file_path: str) -> list[DetectedApiPattern]:
    patterns: list[DetectedApiPattern] = []

    for match in AXIOS_INSTANCE_CONFIG_PATTERN.finditer(content):
        body = match.group("body")
        path_match = URL_PROPERTY_PATTERN.search(body)
        if path_match is None:
            continue

        patterns.append(
            DetectedApiPattern(
                source_type="frontend_call",
                framework="axios",
                method=_extract_method(body),
                path=path_match.group("path"),
                file_path=file_path,
                line_number=_line_number_for_index(content, match.start()),
            )
        )

    return patterns


def _detect_frontend_calls(line: str, file_path: str, line_number: int) -> list[DetectedApiPattern]:
    patterns: list[DetectedApiPattern] = []

    for match in AXIOS_METHOD_CALL_PATTERN.finditer(line):
        patterns.append(
            DetectedApiPattern(
                source_type="frontend_call",
                framework="axios",
                method=match.group(1).lower(),
                path=match.group("path"),
                file_path=file_path,
                line_number=line_number,
            )
        )

    for match in AXIOS_DIRECT_CALL_PATTERN.finditer(line):
        patterns.append(
            DetectedApiPattern(
                source_type="frontend_call",
                framework="axios",
                method=None,
                path=match.group("path"),
                file_path=file_path,
                line_number=line_number,
            )
        )

    for match in FETCH_CALL_PATTERN.finditer(line):
        patterns.append(
            DetectedApiPattern(
                source_type="frontend_call",
                framework="fetch",
                method=_extract_method(match.group("options")),
                path=match.group("path"),
                file_path=file_path,
                line_number=line_number,
            )
        )

    for match in WRAPPER_METHOD_CALL_PATTERN.finditer(line):
        patterns.append(
            DetectedApiPattern(
                source_type="frontend_call",
                framework="axios",
                method=match.group(1).lower(),
                path=match.group("path"),
                file_path=file_path,
                line_number=line_number,
            )
        )

    object_call = _detect_object_style_frontend_call(line, file_path, line_number)
    if object_call is not None:
        patterns.append(object_call)

    return patterns


# Mock detector area.
def _detect_mock_definitions(line: str, file_path: str, line_number: int) -> list[DetectedApiPattern]:
    patterns: list[DetectedApiPattern] = []

    for match in MOCK_ADAPTER_PATTERN.finditer(line):
        patterns.append(
            DetectedApiPattern(
                source_type="mock_definition",
                framework="axios",
                method=MOCK_METHOD_MAP[match.group(1)],
                path=match.group("path"),
                file_path=file_path,
                line_number=line_number,
            )
        )

    for match in MSW_ROUTE_PATTERN.finditer(line):
        patterns.append(
            DetectedApiPattern(
                source_type="mock_definition",
                framework="fetch",
                method=match.group(1).lower(),
                path=match.group("path"),
                file_path=file_path,
                line_number=line_number,
            )
        )

    for match in MOCKJS_PATTERN.finditer(line):
        method = match.group("method")
        patterns.append(
            DetectedApiPattern(
                source_type="mock_definition",
                framework="fetch",
                method=method.lower() if method is not None else None,
                path=match.group("path"),
                file_path=file_path,
                line_number=line_number,
            )
        )

    return patterns


# Backend detector area.
def _detect_backend_routes(
    line: str,
    file_path: str,
    line_number: int,
    framework_context: str | None,
) -> list[DetectedApiPattern]:
    patterns: list[DetectedApiPattern] = []

    # Node.js backend frameworks.
    for match in EXPRESS_ROUTE_PATTERN.finditer(line):
        patterns.append(
            DetectedApiPattern(
                source_type="backend_route",
                framework="express",
                method=match.group(1).lower(),
                path=match.group("path"),
                file_path=file_path,
                line_number=line_number,
            )
        )

    # Python backend frameworks.
    for match in PYTHON_ROUTE_DECORATOR_PATTERN.finditer(line):
        framework = _resolve_python_route_framework(match.group(1), framework_context)
        method = _extract_python_route_method(match.group(1), match.group("options"))
        patterns.append(
            DetectedApiPattern(
                source_type="backend_route",
                framework=framework,
                method=method,
                path=match.group("path"),
                file_path=file_path,
                line_number=line_number,
            )
        )

    # ASP.NET backend frameworks.
    for match in ASPNET_HTTP_ATTRIBUTE_PATTERN.finditer(line):
        path = match.group("path")
        patterns.append(
            DetectedApiPattern(
                source_type="backend_route",
                framework="aspnet",
                method=match.group(1).lower(),
                path=path if path != "" else None,
                file_path=file_path,
                line_number=line_number,
            )
        )

    for match in ASPNET_ROUTE_ATTRIBUTE_PATTERN.finditer(line):
        patterns.append(
            DetectedApiPattern(
                source_type="backend_route",
                framework="aspnet",
                method=None,
                path=match.group("path"),
                file_path=file_path,
                line_number=line_number,
            )
        )

    return patterns


# Shared frontend helpers.
def _detect_object_style_frontend_call(
    line: str,
    file_path: str,
    line_number: int,
) -> DetectedApiPattern | None:
    if not any(call_name in line for call_name in ("axios(", "request(", "$http(", "apiClient(", "http(")):
        return None

    path_match = URL_PROPERTY_PATTERN.search(line)
    if path_match is None:
        return None

    method = _extract_method(line)
    framework = "axios" if "axios(" in line else "fetch"
    return DetectedApiPattern(
        source_type="frontend_call",
        framework=framework,
        method=method,
        path=path_match.group("path"),
        file_path=file_path,
        line_number=line_number,
    )


# Shared parsing helpers.
def _extract_method(text: str) -> str | None:
    method_match = METHOD_PROPERTY_PATTERN.search(text)
    if method_match is None:
        return None
    return method_match.group("method").lower()


def _line_number_for_index(content: str, index: int) -> int:
    return content.count("\n", 0, index) + 1


# Python backend helpers.
def _extract_python_route_method(decorator_method: str, options: str) -> str | None:
    method = decorator_method.lower()
    if method != "route":
        return method

    flask_method_match = FLASK_METHODS_PATTERN.search(options)
    if flask_method_match is None:
        return None
    return flask_method_match.group("method").lower()


def _resolve_python_route_framework(decorator_method: str, framework_context: str | None) -> str:
    if decorator_method.lower() == "route":
        return "flask"
    if framework_context is not None:
        return framework_context
    return "fastapi"


def _detect_python_framework_context(content: str) -> str | None:
    if "from fastapi" in content or "import fastapi" in content:
        return "fastapi"
    if "from flask" in content or "import flask" in content:
        return "flask"
    return None
