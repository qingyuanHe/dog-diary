"""
Pytest configuration and fixtures for the Dog Diary project.
"""
import pytest
import tempfile
import shutil
from pathlib import Path
from unittest.mock import Mock, MagicMock
from flask import Flask


@pytest.fixture
def app(monkeypatch):
    """Create and configure a test Flask app instance."""
    # Import app module
    import app as app_module
    from app import app as flask_app

    # Configure for testing
    flask_app.config['TESTING'] = True
    flask_app.config['UPLOAD_FOLDER'] = tempfile.mkdtemp()
    flask_app.config['DIARY_FOLDER'] = tempfile.mkdtemp()
    flask_app.config['RAW_FOLDER'] = tempfile.mkdtemp()

    # Create a real StorageManager with test directories
    from src.storage import StorageManager
    test_storage = StorageManager()
    test_storage.upload_folder = Path(flask_app.config['UPLOAD_FOLDER'])
    test_storage.raw_folder = Path(flask_app.config['RAW_FOLDER'])
    test_storage.diary_folder = Path(flask_app.config['DIARY_FOLDER'])
    test_storage.upload_folder.mkdir(parents=True, exist_ok=True)
    test_storage.raw_folder.mkdir(parents=True, exist_ok=True)
    test_storage.diary_folder.mkdir(parents=True, exist_ok=True)

    # Set the global instances for testing (bypass lazy initialization)
    app_module._storage = test_storage
    app_module._analyzer = MagicMock()
    app_module._generator = MagicMock()

    yield flask_app

    # Cleanup
    shutil.rmtree(flask_app.config['UPLOAD_FOLDER'], ignore_errors=True)
    shutil.rmtree(flask_app.config['DIARY_FOLDER'], ignore_errors=True)
    shutil.rmtree(flask_app.config['RAW_FOLDER'], ignore_errors=True)

    # Reset global instances
    app_module._storage = None
    app_module._analyzer = None
    app_module._generator = None


@pytest.fixture
def client(app):
    """Create a test client for the Flask app."""
    return app.test_client()


@pytest.fixture
def mock_anthropic_client():
    """Mock Anthropic API client."""
    mock_client = MagicMock()

    # Mock response structure
    mock_response = Mock()
    mock_response.content = [Mock(type="text", text="测试日记内容")]
    mock_response.usage = Mock(input_tokens=100, output_tokens=50)

    mock_client.messages.create.return_value = mock_response

    return mock_client


@pytest.fixture
def sample_image_path(tmp_path):
    """Create a sample test image file."""
    image_path = tmp_path / "test_dog.jpg"
    # Create a minimal valid JPEG file
    image_path.write_bytes(
        b'\xff\xd8\xff\xe0\x00\x10JFIF\x00\x01\x01\x00\x00\x01\x00\x01\x00\x00'
        b'\xff\xdb\x00C\x00\x08\x06\x06\x07\x06\x05\x08\x07\x07\x07\t\t\x08\n\x0c'
        b'\x14\r\x0c\x0b\x0b\x0c\x19\x12\x13\x0f\x14\x1d\x1a\x1f\x1e\x1d\x1a\x1c'
        b'\x1c $.\' ",#\x1c\x1c(7),01444\x1f\'9=82<.342\xff\xc0\x00\x0b\x08\x00\x01'
        b'\x00\x01\x01\x01\x11\x00\xff\xc4\x00\x14\x00\x01\x00\x00\x00\x00\x00\x00'
        b'\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\xff\xda\x00\x08\x01\x01\x00\x00'
        b'?\x00\x7f\xff\xd9'
    )
    return str(image_path)


@pytest.fixture
def sample_diary_data():
    """Sample diary data for testing."""
    return {
        "date": "2024-03-23",
        "title": "快乐的一天",
        "content": "今天天气真好，我和主人去公园玩了。",
        "mood": ["开心", "兴奋"],
        "images": ["static/uploads/test.jpg"],
        "created_at": "2024-03-23T10:00:00"
    }
