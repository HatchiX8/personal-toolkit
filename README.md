# Personal Toolkit

本專案是一組本機開發輔助工具，目前包含：

- `project_analyzer.py`：掃描指定專案並產生架構摘要。
- `api_analyzer.py`：掃描指定專案中的 API 相關檔案、endpoint 與分層風險。

工具以 Python 標準函式庫為主，入口腳本位於專案根目錄，可直接用 `python` 執行。

## 環境需求

- Python 3.10 以上
- Windows PowerShell、Command Prompt 或其他可執行 Python 的終端機

目前專案沒有 `requirements.txt` 或 `pyproject.toml`，一般情況下不需要額外安裝第三方套件。

## 專案結構

```txt
personal-toolkit/
├─ project_analyzer.py
├─ api_analyzer.py
└─ src/
   ├─ project_analyzer/
   └─ api_analyzer/
```

根目錄的兩個 `.py` 檔是執行入口。它們會先把 `src` 加入 Python import path，再呼叫對應套件內的 CLI。

## 使用方式

請先切換到本專案根目錄：

```powershell
cd D:\OLD\tool\personal-toolkit
```

### 產生專案架構摘要

```powershell
python project_analyzer.py <要分析的專案路徑>
```

範例：

```powershell
python project_analyzer.py D:\OLD\tool\personal-toolkit
```

執行後會在目標專案根目錄產生：

```txt
architecture-summary.md
```

報告內容包含：

- 專案路徑
- README 是否存在
- 可能使用的技術
- 檔案數與資料夾數
- 副檔名統計
- 行數統計
- 大型檔案提示
- 可能的模組資料夾與入口檔案
- 靜態分析風險

### 產生 API 摘要

```powershell
python api_analyzer.py <要分析的專案路徑>
```

範例：

```powershell
python api_analyzer.py D:\OLD\tool\personal-toolkit
```

執行後會在目標專案根目錄產生：

```txt
api-summary.md
```

報告內容包含：

- 偵測到的 API 檔案數量
- 偵測到的 endpoint 數量
- 可能使用的後端框架
- HTTP method 統計
- endpoint 清單
- API 檔案分布
- controller / service 結構提示
- API 集中度與分層風險

## 查看指令說明

```powershell
python project_analyzer.py --help
python api_analyzer.py --help
```

## 掃描規則摘要

`project_analyzer.py` 會讀取目標專案的 `.gitignore`，並合併工具內建的預設排除規則，避免掃描常見快取、建置產物與不必要資料夾。

`api_analyzer.py` 會掃描常見 API 相關副檔名，例如 `.cs`、`.js`、`.jsx`、`.py`、`.ts`、`.tsx`，並略過 `.git`、`build`、`dist`、`node_modules`、`__pycache__` 等資料夾。

目前 API 偵測涵蓋常見模式：

- axios / fetch / request wrapper
- Express route
- Python route decorator
- ASP.NET route attribute
- Mock Adapter / MSW / Mock.js

## 注意事項

- 工具會在「被分析的專案根目錄」寫入報告檔。
- 若目標路徑不存在，會顯示 `專案路徑不存在`。
- 若目標路徑不是資料夾，會顯示 `專案路徑不是資料夾`。
- 報告採 UTF-8 寫入，適合包含中文內容的專案。
- 靜態分析結果是輔助判斷，endpoint 命名、分層風險與技術棧仍建議由工程師人工確認。
