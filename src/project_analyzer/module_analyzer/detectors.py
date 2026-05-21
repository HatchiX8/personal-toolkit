import os
from pathlib import Path

from project_analyzer.module_analyzer.rules import (
    ENTRY_FILE_NAMES,
    EXCLUDE_DIRECTORY_NAMES,
    LAYER_DIRECTORY_RULES,
    MODULE_DIRECTORY_NAMES,
)
from project_analyzer.module_analyzer.types import (
    DetectedEntryFile,
    DetectedModuleDirectory,
)

## 遍歷專案資料夾，避開排除目錄，尋找符合 MODULE_DIRECTORY_NAMES 的資料夾，最後回傳每個目標資料夾是否存在與實際路徑。
def detect_module_directories(root_path: Path) -> list[DetectedModuleDirectory]:
    detected_directory_paths: dict[str, Path] = {} # 暫存的字典，用來暫時保存找到的模組資料夾名稱和對應的路徑

    # 使用 os.walk 遍歷專案根目錄下的所有子目錄和檔案
    for current_dir_text, dir_names, _file_names in os.walk(root_path):
        # 排除被過濾掉的資料夾
        dir_names[:] = [
            dir_name
            for dir_name in dir_names
            if dir_name not in EXCLUDE_DIRECTORY_NAMES
        ]

        current_dir = Path(current_dir_text)
        # 檢查目前資料夾內的子資料夾
        for dir_name in dir_names:
            # 如果這個資料夾不是我要偵測的模組名稱，就跳過
            if dir_name not in MODULE_DIRECTORY_NAMES or dir_name in detected_directory_paths:
                continue

            detected_directory_paths[dir_name] = current_dir / dir_name
            
    # 開始把剛剛暫存的 dict 轉成正式資料模型
    detected_directories: list[DetectedModuleDirectory] = []
    # 每個規則中的資料夾都會產生一筆結果
    for directory_name in MODULE_DIRECTORY_NAMES:
        directory_path = detected_directory_paths.get(directory_name)
        exists = directory_path is not None
        detected_directories.append(
            DetectedModuleDirectory(
                name=directory_name,
                exists=exists,
                path=str(directory_path) if directory_path is not None else None,
            )
        )

    return detected_directories

## 根據已偵測到的資料夾，推測專案有哪些架構層
def detect_layers(module_directories: list[DetectedModuleDirectory]) -> list[str]:
    
    # 建立目前專案實際存在的資料夾名稱集合
    existing_directory_names = {
        module_directory.name
        for module_directory in module_directories
        if module_directory.exists
    }
    layers: list[str] = []

    #遍歷 layer 規則，如果專案存在規則中任一資料夾，就把這個 layer 加入結果
    for layer_name, directory_names in LAYER_DIRECTORY_RULES.items():
        if any(directory_name in existing_directory_names for directory_name in directory_names):
            layers.append(layer_name)

    return layers


## 會遍歷專案資料夾，尋找符合 ENTRY_FILE_NAMES 的檔案，最後回傳每個目標檔案的名稱與實際路徑。
def detect_entry_files(root_path: Path) -> list[DetectedEntryFile]:
    entry_files: list[DetectedEntryFile] = []

    # 使用 os.walk 遍歷專案根目錄下的所有子目錄和檔案
    for current_dir_text, dir_names, file_names in os.walk(root_path):
        dir_names[:] = [
            dir_name
            for dir_name in dir_names
            if dir_name not in EXCLUDE_DIRECTORY_NAMES
        ]

        # 只會偵測 ENTRY_FILE_NAMES 中的檔案，其他的都不會理會
        current_dir = Path(current_dir_text)
        for file_name in file_names:
            if file_name not in ENTRY_FILE_NAMES:
                continue

            file_path = current_dir / file_name
            entry_files.append(
                DetectedEntryFile(
                    name=file_name,
                    path=str(file_path),
                )
            )

    return sorted(entry_files, key=lambda entry_file: entry_file.path)
