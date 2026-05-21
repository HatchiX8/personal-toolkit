import argparse # python內建 CLI參數解析器
from pathlib import Path #將路徑轉換成Path物件 path('路徑')

from project_analyzer.app import run # 匯入主要邏輯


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


# 入口函式，整個CLI從這邊開始執行
def main() -> None: ## None代表沒有任何回傳值
    # 建立CLI解析器
    parser = ChineseArgumentParser(
        description="掃描專案資料夾並產生架構摘要。",
        usage="python -m project_analyzer.cli [-h] 專案路徑",
        add_help=False,
    )
    parser.add_argument("-h", "--help", action="help", help="顯示說明並結束。")

    # 定義CLI參數，這裡是必須提供的專案路徑
    parser.add_argument("project_path", metavar="專案路徑", type=Path, help="要分析的專案資料夾路徑。")
    args = parser.parse_args()

    run(args.project_path)

## 執行入口函式
if __name__ == "__main__":
    main()
