from dataclasses import dataclass


@dataclass(frozen=True)
class HttpMethodMetrics:
    get_count: int
    post_count: int
    put_count: int
    patch_count: int
    delete_count: int


@dataclass(frozen=True)
class FileApiMetric:
    file_path: str
    api_count: int


@dataclass(frozen=True)
class ApiMetricsResult:
    endpoint_count: int
    method_metrics: HttpMethodMetrics
    file_api_counts: list[FileApiMetric]
    excessive_api_files: list[FileApiMetric]
    excessive_api_threshold: int
