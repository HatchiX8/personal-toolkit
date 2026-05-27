"""
API pattern extractor rule groups are kept in one file for now.

Future split map:
- shared scan rules -> rules.py
- frontend call rules -> detectors/frontend.py
- mock definition rules -> detectors/mock.py
- Node.js backend rules -> detectors/node.py
- Python backend rules -> detectors/python.py
- ASP.NET backend rules -> detectors/aspnet.py
"""

from re import Pattern
import re

# Shared scan rules.
ROUTE_PATTERN_FILE_EXTENSIONS = {
    ".cs",
    ".js",
    ".jsx",
    ".py",
    ".ts",
    ".tsx",
}

ROUTE_PATTERN_EXCLUDE_DIRECTORY_NAMES = {
    ".git",
    "build",
    "dist",
    "node_modules",
    "__pycache__",
}

# Shared HTTP metadata.
HTTP_METHODS = {
    "all",
    "delete",
    "get",
    "head",
    "options",
    "patch",
    "post",
    "put",
}

# Mock API framework mapping.
MOCK_METHOD_MAP = {
    "onDelete": "delete",
    "onGet": "get",
    "onHead": "head",
    "onOptions": "options",
    "onPatch": "patch",
    "onPost": "post",
    "onPut": "put",
}

# Frontend call patterns.
AXIOS_METHOD_CALL_PATTERN = re.compile(
    r"(?<!['\"])\baxios\.(get|post|put|patch|delete|head|options)(?:\s*<[^(\n]+>)?\s*\(\s*(['\"])(?P<path>[^'\"]+)\2",
    re.IGNORECASE,
)
AXIOS_INSTANCE_CONFIG_PATTERN = re.compile(
    r"(?<!['\"])\baxios\.instance\s*\(\s*\{(?P<body>.*?)\}\s*\)",
    re.IGNORECASE | re.DOTALL,
)
AXIOS_DIRECT_CALL_PATTERN = re.compile(
    r"(?<!['\"])\baxios\s*\(\s*(['\"])(?P<path>[^'\"]+)\1",
    re.IGNORECASE,
)
FETCH_CALL_PATTERN = re.compile(
    r"(?<!['\"])\bfetch\s*\(\s*(['\"])(?P<path>[^'\"]+)\1(?P<options>[^)]*)",
    re.IGNORECASE,
)
WRAPPER_METHOD_CALL_PATTERN = re.compile(
    r"(?<!['\"])\b(?:request|apiClient|http|\$http|instance)\.(get|post|put|patch|delete|head|options)(?:\s*<[^(\n]+>)?\s*\(\s*(['\"])(?P<path>[^'\"]+)\2",
    re.IGNORECASE,
)

# Node.js backend route patterns.
EXPRESS_ROUTE_PATTERN = re.compile(
    r"(?<![@'\"])\b(?:app|router|server)\.(get|post|put|patch|delete|head|options|all)\s*\(\s*(['\"])(?P<path>[^'\"]+)\2",
    re.IGNORECASE,
)

# Python backend route patterns.
PYTHON_ROUTE_DECORATOR_PATTERN = re.compile(
    r"^\s*@(?:app|router|blueprint|bp)\.(get|post|put|patch|delete|head|options|route)\s*\(\s*(['\"])(?P<path>[^'\"]+)\2(?P<options>.*)",
    re.IGNORECASE,
)

# ASP.NET backend route patterns.
ASPNET_HTTP_ATTRIBUTE_PATTERN = re.compile(
    r"\[Http(Get|Post|Put|Patch|Delete|Head|Options)(?:\s*\(\s*(['\"])(?P<path>[^'\"]*)\2\s*\))?\]",
    re.IGNORECASE,
)
ASPNET_ROUTE_ATTRIBUTE_PATTERN = re.compile(
    r"\[Route\s*\(\s*(['\"])(?P<path>[^'\"]*)\1\s*\)\]",
    re.IGNORECASE,
)

# Mock API definition patterns.
MOCK_ADAPTER_PATTERN = re.compile(
    r"(?<!['\"])\bmock\.(onGet|onPost|onPut|onPatch|onDelete|onHead|onOptions)\s*\(\s*(['\"])(?P<path>[^'\"]+)\2",
    re.IGNORECASE,
)
MSW_ROUTE_PATTERN = re.compile(
    r"(?<!['\"])\b(?:rest|http)\.(get|post|put|patch|delete|head|options)\s*\(\s*(['\"])(?P<path>[^'\"]+)\2",
    re.IGNORECASE,
)
MOCKJS_PATTERN = re.compile(
    r"(?<!['\"])\bMock\.mock\s*\(\s*(['\"])(?P<path>[^'\"]+)\1(?:\s*,\s*(['\"])(?P<method>get|post|put|patch|delete|head|options)\3)?",
    re.IGNORECASE,
)

# Shared object/config parsing patterns.
METHOD_PROPERTY_PATTERN = re.compile(
    r"\bmethod\s*:\s*(['\"])(?P<method>get|post|put|patch|delete|head|options)\1",
    re.IGNORECASE,
)
URL_PROPERTY_PATTERN = re.compile(
    r"\b(?:url|baseURL)\s*:\s*(['\"])(?P<path>[^'\"]+)\1",
    re.IGNORECASE,
)
FLASK_METHODS_PATTERN = re.compile(
    r"\bmethods\s*=\s*\[[^\]]*(['\"])(?P<method>get|post|put|patch|delete|head|options)\1",
    re.IGNORECASE,
)

COMPILED_PATTERNS: tuple[Pattern[str], ...] = (
    AXIOS_METHOD_CALL_PATTERN,
    AXIOS_INSTANCE_CONFIG_PATTERN,
    AXIOS_DIRECT_CALL_PATTERN,
    FETCH_CALL_PATTERN,
    WRAPPER_METHOD_CALL_PATTERN,
    EXPRESS_ROUTE_PATTERN,
    PYTHON_ROUTE_DECORATOR_PATTERN,
    ASPNET_HTTP_ATTRIBUTE_PATTERN,
    ASPNET_ROUTE_ATTRIBUTE_PATTERN,
    MOCK_ADAPTER_PATTERN,
    MSW_ROUTE_PATTERN,
    MOCKJS_PATTERN,
)
