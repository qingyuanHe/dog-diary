import json
import os
import shutil
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any
from werkzeug.utils import secure_filename
from config import Config
from src.file_validator import validate_uploaded_file, FileValidationError

logger = logging.getLogger(__name__)


class StorageManager:
    """管理文件存储和日记数据"""

    def __init__(self):
        self.upload_folder = Path(Config.UPLOAD_FOLDER)
        self.raw_folder = Path(Config.RAW_FOLDER)
        self.diary_folder = Path(Config.DIARY_FOLDER)

        # 确保目录存在
        self.upload_folder.mkdir(parents=True, exist_ok=True)
        self.raw_folder.mkdir(parents=True, exist_ok=True)
        self.diary_folder.mkdir(parents=True, exist_ok=True)

    def save_uploaded_file(self, file, date: str) -> str:
        """保存上传的文件（带验证）"""
        if not file or not Config.allowed_file(file.filename):
            raise ValueError(f"不支持的文件类型: {file.filename}")

        # 生成安全的文件名
        timestamp = datetime.now().strftime('%H%M%S')
        ext = Path(file.filename).suffix
        filename = secure_filename(f"{date}_{timestamp}{ext}")

        # 保存到 uploads 目录
        filepath = self.upload_folder / filename
        file.save(str(filepath))

        try:
            # 验证文件
            validation_result = validate_uploaded_file(str(filepath), file.filename)
            logger.info(
                f"File validated: {filename}, "
                f"size={validation_result['file_size']}, "
                f"dimensions={validation_result['dimensions']}"
            )

            # 备份到 raw 目录
            raw_filepath = self.raw_folder / filename
            shutil.copy2(str(filepath), str(raw_filepath))

            # 返回路径（尝试相对路径，失败则返回绝对路径）
            try:
                return str(filepath.relative_to(Path.cwd()))
            except ValueError:
                # 文件不在 cwd 下（例如测试中的临时目录）
                return str(filepath)

        except FileValidationError as e:
            # 验证失败，删除文件
            logger.error(f"File validation failed for {filename}: {str(e)}")
            if filepath.exists():
                filepath.unlink()
            raise ValueError(str(e))

    def save_diary(self, diary_data: Dict[str, Any]) -> str:
        """保存日记到 JSON 文件"""
        date = diary_data['date']
        filename = f"{date}.json"
        filepath = self.diary_folder / filename

        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(diary_data, f, ensure_ascii=False, indent=2)

        return str(filepath)

    def get_diary_by_date(self, date: str) -> Optional[Dict[str, Any]]:
        """获取指定日期的日记"""
        filename = f"{date}.json"
        filepath = self.diary_folder / filename

        if not filepath.exists():
            return None

        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)

    def get_all_diaries(self) -> List[Dict[str, Any]]:
        """获取所有日记，按日期倒序"""
        diaries = []

        for filepath in self.diary_folder.glob('*.json'):
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    diary = json.load(f)
                    diaries.append(diary)
            except Exception as e:
                print(f"读取日记失败 {filepath}: {e}")

        # 按日期倒序排序
        diaries.sort(key=lambda x: x.get('date', ''), reverse=True)
        return diaries

    def delete_diary(self, date: str) -> bool:
        """删除指定日期的日记"""
        filename = f"{date}.json"
        filepath = self.diary_folder / filename

        if filepath.exists():
            filepath.unlink()
            return True
        return False

    def diary_exists(self, date: str) -> bool:
        """检查指定日期的日记是否存在"""
        filename = f"{date}.json"
        filepath = self.diary_folder / filename
        return filepath.exists()
