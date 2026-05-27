from api_analyzer.extractors.types import DetectedApiPattern, RoutePatternScanResult
from api_analyzer.metrics.rules import COUNTED_HTTP_METHODS, EXCESSIVE_API_COUNT_THRESHOLD
from api_analyzer.metrics.types import ApiMetricsResult, FileApiMetric, HttpMethodMetrics


def analyze_api_metrics(
    extractor_result: RoutePatternScanResult,
    excessive_api_threshold: int = EXCESSIVE_API_COUNT_THRESHOLD,
) -> ApiMetricsResult:
    countable_patterns = [
        pattern
        for pattern in extractor_result.patterns
        if _is_countable_api_pattern(pattern)
    ]

    method_metrics = _build_method_metrics(countable_patterns)
    file_api_counts = _build_file_api_counts(countable_patterns)

    return ApiMetricsResult(
        endpoint_count=len(countable_patterns),
        method_metrics=method_metrics,
        file_api_counts=file_api_counts,
        excessive_api_files=[
            file_metric
            for file_metric in file_api_counts
            if file_metric.api_count > excessive_api_threshold
        ],
        excessive_api_threshold=excessive_api_threshold,
    )


def _is_countable_api_pattern(pattern: DetectedApiPattern) -> bool:
    return pattern.path is not None or _normalize_method(pattern.method) in COUNTED_HTTP_METHODS


def _build_method_metrics(patterns: list[DetectedApiPattern]) -> HttpMethodMetrics:
    method_counts = {
        "delete": 0,
        "get": 0,
        "patch": 0,
        "post": 0,
        "put": 0,
    }

    for pattern in patterns:
        method = _normalize_method(pattern.method)
        if method not in method_counts:
            continue
        method_counts[method] += 1

    return HttpMethodMetrics(
        get_count=method_counts["get"],
        post_count=method_counts["post"],
        put_count=method_counts["put"],
        patch_count=method_counts["patch"],
        delete_count=method_counts["delete"],
    )


def _build_file_api_counts(patterns: list[DetectedApiPattern]) -> list[FileApiMetric]:
    file_counts: dict[str, int] = {}

    for pattern in patterns:
        file_counts[pattern.file_path] = file_counts.get(pattern.file_path, 0) + 1

    return [
        FileApiMetric(file_path=file_path, api_count=api_count)
        for file_path, api_count in sorted(
            file_counts.items(),
            key=lambda item: (-item[1], item[0]),
        )
    ]


def _normalize_method(method: str | None) -> str | None:
    if method is None:
        return None
    return method.lower()
