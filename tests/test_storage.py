"""
Tests for the StorageManager class.
"""
import json
import pytest
from pathlib import Path
from src.storage import StorageManager
from werkzeug.datastructures import FileStorage
from io import BytesIO


class TestStorageManager:
    """Test suite for StorageManager."""

    @pytest.fixture
    def storage(self, tmp_path):
        """Create a StorageManager instance with temporary directories."""
        storage = StorageManager()
        storage.upload_folder = tmp_path / "uploads"
        storage.raw_folder = tmp_path / "raw"
        storage.diary_folder = tmp_path / "diaries"

        storage.upload_folder.mkdir(parents=True, exist_ok=True)
        storage.raw_folder.mkdir(parents=True, exist_ok=True)
        storage.diary_folder.mkdir(parents=True, exist_ok=True)

        return storage

    def test_save_uploaded_file(self, storage):
        """Test saving an uploaded file."""
        from PIL import Image
        import io

        # Create a valid test image
        img = Image.new('RGB', (50, 50), color='green')
        img_bytes = io.BytesIO()
        img.save(img_bytes, 'JPEG')
        img_bytes.seek(0)

        # Create a mock file
        file = FileStorage(
            stream=img_bytes,
            filename="test_dog.jpg",
            content_type="image/jpeg"
        )

        # Save the file
        filepath = storage.save_uploaded_file(file, "2024-03-23")

        # Verify file was saved
        assert Path(filepath).exists()
        assert "2024-03-23" in filepath
        assert filepath.endswith(".jpg")

        # Verify backup was created
        filename = Path(filepath).name
        backup_path = storage.raw_folder / filename
        assert backup_path.exists()

    def test_save_uploaded_file_invalid_type(self, storage):
        """Test that invalid file types are rejected."""
        file = FileStorage(
            stream=BytesIO(b"content"),
            filename="test.txt",
            content_type="text/plain"
        )

        with pytest.raises(ValueError, match="不支持的文件类型"):
            storage.save_uploaded_file(file, "2024-03-23")

    def test_save_diary(self, storage, sample_diary_data):
        """Test saving diary data to JSON."""
        filepath = storage.save_diary(sample_diary_data)

        # Verify file was created
        assert Path(filepath).exists()
        assert filepath.endswith(".json")

        # Verify content
        with open(filepath, 'r', encoding='utf-8') as f:
            saved_data = json.load(f)
        assert saved_data == sample_diary_data

    def test_get_diary_by_date(self, storage, sample_diary_data):
        """Test retrieving a diary by date."""
        # Save a diary first
        storage.save_diary(sample_diary_data)

        # Retrieve it
        diary = storage.get_diary_by_date("2024-03-23")

        assert diary is not None
        assert diary["date"] == "2024-03-23"
        assert diary["title"] == sample_diary_data["title"]

    def test_get_diary_by_date_not_found(self, storage):
        """Test retrieving a non-existent diary."""
        diary = storage.get_diary_by_date("2099-12-31")
        assert diary is None

    def test_get_all_diaries(self, storage, sample_diary_data):
        """Test retrieving all diaries sorted by date."""
        # Create multiple diaries
        diaries_data = [
            {**sample_diary_data, "date": "2024-03-21"},
            {**sample_diary_data, "date": "2024-03-23"},
            {**sample_diary_data, "date": "2024-03-22"},
        ]

        for diary_data in diaries_data:
            storage.save_diary(diary_data)

        # Retrieve all
        all_diaries = storage.get_all_diaries()

        assert len(all_diaries) == 3
        # Should be sorted by date descending
        assert all_diaries[0]["date"] == "2024-03-23"
        assert all_diaries[1]["date"] == "2024-03-22"
        assert all_diaries[2]["date"] == "2024-03-21"

    def test_delete_diary(self, storage, sample_diary_data):
        """Test deleting a diary."""
        # Save a diary first
        storage.save_diary(sample_diary_data)

        # Delete it
        result = storage.delete_diary("2024-03-23")
        assert result is True

        # Verify it's gone
        diary = storage.get_diary_by_date("2024-03-23")
        assert diary is None

    def test_delete_diary_not_found(self, storage):
        """Test deleting a non-existent diary."""
        result = storage.delete_diary("2099-12-31")
        assert result is False

    def test_diary_exists(self, storage, sample_diary_data):
        """Test checking if a diary exists."""
        # Should not exist initially
        assert storage.diary_exists("2024-03-23") is False

        # Save a diary
        storage.save_diary(sample_diary_data)

        # Should exist now
        assert storage.diary_exists("2024-03-23") is True
