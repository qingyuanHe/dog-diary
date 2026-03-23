"""
Pytest configuration and fixtures for the Dog Diary project.
"""
import pytest
import tempfile
import shutil
from pathlib import Path
from unittest.mock import Mock, MagicMock, patch
from flask import Flask
from PIL import Image
import io


@pytest.fixture(autouse=True)
def mock_cost_tracker(monkeypatch):
    """Mock the cost tracker globally for all tests."""
    mock_tracker = MagicMock()
    mock_tracker.track_api_call.return_value = {
        'timestamp': '2024-03-23T10:00:00',
        'operation': 'test',
        'total_cost': 0.001
    }

    # Mock the get_cost_tracker function
    monkeypatch.setattr('src.cost_tracker.get_cost_tracker', lambda: mock_tracker)
    monkeypatch.setattr('src.analyzer.cost_tracker', mock_tracker)
    monkeypatch.setattr('src.diary_generator.cost_tracker', mock_tracker)

    return mock_tracker


@pytest.fixture
def app(monkeypatch):
    """Create and configure a test Flask app instance."""
    # Import app module
    import app as app_module
    from app import app as flask_app

    # Configure for testing
    flask_app.config['TESTING'] = True
    flask_app.config['WTF_CSRF_ENABLED'] = False  # 禁用 CSRF 保护用于测试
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
    """Create a valid sample test image file."""
    image_path = tmp_path / "test_dog.jpg"

    # Create a valid JPEG image using PIL
    img = Image.new('RGB', (100, 100), color='red')
    img.save(str(image_path), 'JPEG')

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
