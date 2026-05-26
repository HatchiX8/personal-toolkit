import argparse
from pathlib import Path

from api_analyzer.app import run
from api_analyzer.scanner import ApiScanResult


class ChineseArgumentParser(argparse.ArgumentParser):
    def format_help(self) -> str:
        help_text = super().format_help()
        return (
            help_text
            .replace("usage:", "用法：")
            .replace("positional arguments:", "必要參數：")
            .replace("options:", "選項：")
        )

    def format_usage(self) -> str:
        return super().format_usage().replace("usage:", "用法：")


def main() -> None:
    parser = ChineseArgumentParser(
        description="掃描專案資料夾並統計可能的 API 檔案。",
        usage="python api_analyzer.py [-h] 專案路徑",
        add_help=False,
    )
    parser.add_argument("-h", "--help", action="help", help="顯示說明並結束。")
    parser.add_argument("project_path", metavar="專案路徑", type=Path, help="要分析的專案資料夾路徑。")

    args = parser.parse_args()
    result = run(args.project_path)
    _print_summary(result)


def _print_summary(result: ApiScanResult) -> None:
    print(f"專案路徑：{result.root_path}")
    print(f"掃描檔案數：{result.scanned_file_count}")
    print(f"可能的 API 檔案數：{result.api_file_count}")

    if not result.api_files:
        return

    print("可能的 API 檔案：")
    for api_file in result.api_files:
        print(f"- {api_file.path}")


if __name__ == "__main__":
    main()
