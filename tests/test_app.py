"""
Integration tests for the Flask application.
"""
import pytest
import json
from io import BytesIO


class TestFlaskApp:
    """Test suite for Flask application routes."""

    def test_index_route(self, client):
        """Test the index page loads successfully."""
        response = client.get('/')
        assert response.status_code == 200
        assert b'<!DOCTYPE html>' in response.data

    def test_history_route(self, client):
        """Test the history page loads successfully."""
        response = client.get('/history')
        assert response.status_code == 200

    def test_upload_success(self, app, client):
        """Test successful file upload and diary generation."""
        # Configure the mock analyzer and generator
        import app as app_module
        from PIL import Image
        import io

        app_module._analyzer.analyze_multiple_images.return_value = [
            {"image_path": "test.jpg", "analysis": "测试分析"}
        ]
        app_module._analyzer.synthesize_day_summary.return_value = "今天很开心"
        app_module._generator.generate_diary.return_value = {
            "date": "2024-03-23",
            "title": "快乐的一天",
            "content": "今天很开心",
            "mood": ["开心"],
            "images": ["test.jpg"],
            "created_at": "2024-03-23T10:00:00"
        }

        # Create a valid test image
        img = Image.new('RGB', (100, 100), color='blue')
        img_bytes = io.BytesIO()
        img.save(img_bytes, 'JPEG')
        img_bytes.seek(0)

        # Create test file
        data = {
            'date': '2024-03-23',
            'images': (img_bytes, 'test.jpg')
        }

        # Upload file
        response = client.post(
            '/upload',
            data=data,
            content_type='multipart/form-data'
        )

        # Verify response
        assert response.status_code == 200
        json_data = json.loads(response.data)
        assert json_data['success'] is True
        assert json_data['date'] == '2024-03-23'

    def test_upload_no_files(self, client):
        """Test upload with no files."""
        data = {'date': '2024-03-23'}

        response = client.post(
            '/upload',
            data=data,
            content_type='multipart/form-data'
        )

        assert response.status_code == 400
        json_data = json.loads(response.data)
        assert json_data['success'] is False
        assert '请至少上传一张图片' in json_data['error']

    def test_upload_duplicate_date(self, client, sample_diary_data):
        """Test upload with duplicate date."""
        # Save a diary first
        import app as app_module
        app_module.get_storage().save_diary(sample_diary_data)

        # Try to upload for the same date
        data = {
            'date': '2024-03-23',
            'images': (BytesIO(b'fake image'), 'test.jpg')
        }

        response = client.post(
            '/upload',
            data=data,
            content_type='multipart/form-data'
        )

        assert response.status_code == 400
        json_data = json.loads(response.data)
        assert '已存在' in json_data['error']

    def test_view_diary_success(self, client, sample_diary_data):
        """Test viewing an existing diary."""
        # Save a diary first
        import app as app_module
        app_module.get_storage().save_diary(sample_diary_data)

        # View the diary
        response = client.get('/diary/2024-03-23')

        assert response.status_code == 200
        assert '2024-03-23' in response.data.decode('utf-8')

    def test_view_diary_not_found(self, client):
        """Test viewing a non-existent diary."""
        response = client.get('/diary/2099-12-31')

        assert response.status_code == 404
        assert '未找到' in response.data.decode('utf-8')

    def test_delete_diary_success(self, client, sample_diary_data):
        """Test deleting an existing diary."""
        # Save a diary first
        import app as app_module
        app_module.get_storage().save_diary(sample_diary_data)

        # Delete it
        response = client.delete('/api/diary/2024-03-23')

        assert response.status_code == 200
        json_data = json.loads(response.data)
        assert json_data['success'] is True

    def test_delete_diary_not_found(self, client):
        """Test deleting a non-existent diary."""
        response = client.delete('/api/diary/2099-12-31')

        assert response.status_code == 404
        json_data = json.loads(response.data)
        assert json_data['success'] is False

    def test_get_diaries_api(self, client, sample_diary_data):
        """Test getting all diaries via API."""
        # Save some diaries
        import app as app_module
        storage = app_module.get_storage()
        storage.save_diary(sample_diary_data)
        storage.save_diary({**sample_diary_data, "date": "2024-03-24"})

        # Get all diaries
        response = client.get('/api/diaries')

        assert response.status_code == 200
        json_data = json.loads(response.data)
        assert len(json_data) == 2
