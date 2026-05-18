from project_analyzer.scanner.service import scan_project
from project_analyzer.scanner.types import ScanResult

# 定義module 的公開出口，類似ts的export，讓外部只能看到這兩個物件
__all__ = ["ScanResult", "scan_project"]
