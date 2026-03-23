"""
Tests for the ImageAnalyzer class.
"""
import pytest
from unittest.mock import Mock, patch, MagicMock
from src.analyzer import ImageAnalyzer


class TestImageAnalyzer:
    """Test suite for ImageAnalyzer."""

    @pytest.fixture
    def analyzer(self, mock_anthropic_client):
        """Create an ImageAnalyzer instance with mocked API client."""
        with patch('src.analyzer.anthropic.Anthropic') as mock_anthropic:
            mock_anthropic.return_value = mock_anthropic_client
            analyzer = ImageAnalyzer()
            analyzer.client = mock_anthropic_client
            return analyzer

    def test_encode_image_jpg(self, analyzer, sample_image_path):
        """Test encoding a JPG image to base64."""
        image_data, media_type = analyzer._encode_image(sample_image_path)

        assert isinstance(image_data, str)
        assert len(image_data) > 0
        assert media_type == "image/jpeg"

    def test_analyze_image_success(self, analyzer, sample_image_path, mock_anthropic_client):
        """Test successful image analysis."""
        # Configure mock response
        mock_response = Mock()
        mock_response.content = [Mock(type="text", text="我看到了一个美丽的公园")]
        mock_response.usage = Mock(input_tokens=150, output_tokens=30)
        mock_anthropic_client.messages.create.return_value = mock_response

        # Analyze image
        result = analyzer.analyze_image(sample_image_path)

        # Verify result
        assert result["image_path"] == sample_image_path
        assert result["analysis"] == "我看到了一个美丽的公园"
        assert result["usage"]["input_tokens"] == 150
        assert result["usage"]["output_tokens"] == 30

        # Verify API was called correctly
        mock_anthropic_client.messages.create.assert_called_once()
        call_args = mock_anthropic_client.messages.create.call_args
        assert call_args[1]["model"] is not None
        assert call_args[1]["max_tokens"] == 1024

    def test_analyze_multiple_images_success(self, analyzer, sample_image_path, mock_anthropic_client):
        """Test analyzing multiple images."""
        # Configure mock response
        mock_response = Mock()
        mock_response.content = [Mock(type="text", text="测试分析")]
        mock_response.usage = Mock(input_tokens=100, output_tokens=20)
        mock_anthropic_client.messages.create.return_value = mock_response

        # Analyze multiple images
        image_paths = [sample_image_path, sample_image_path]
        results = analyzer.analyze_multiple_images(image_paths)

        # Verify results
        assert len(results) == 2
        assert all(r["analysis"] == "测试分析" for r in results)
        assert mock_anthropic_client.messages.create.call_count == 2

    def test_analyze_multiple_images_with_error(self, analyzer, sample_image_path, mock_anthropic_client):
        """Test analyzing multiple images when one fails."""
        # Configure mock to fail on second call
        mock_response = Mock()
        mock_response.content = [Mock(type="text", text="成功分析")]
        mock_response.usage = Mock(input_tokens=100, output_tokens=20)

        mock_anthropic_client.messages.create.side_effect = [
            mock_response,
            Exception("API Error")
        ]

        # Analyze multiple images
        image_paths = [sample_image_path, sample_image_path]
        results = analyzer.analyze_multiple_images(image_paths)

        # Verify results
        assert len(results) == 2
        assert results[0]["analysis"] == "成功分析"
        assert "error" not in results[0]
        assert results[1]["error"] is True
        assert "分析失败" in results[1]["analysis"]

    def test_synthesize_day_summary_success(self, analyzer, mock_anthropic_client):
        """Test synthesizing a day summary from multiple analyses."""
        # Configure mock response
        mock_response = Mock()
        mock_response.content = [Mock(type="text", text="今天是美好的一天")]
        mock_anthropic_client.messages.create.return_value = mock_response

        # Create sample analyses
        analyses = [
            {"analysis": "早上去了公园", "error": False},
            {"analysis": "下午睡了个午觉", "error": False}
        ]

        # Synthesize summary
        summary = analyzer.synthesize_day_summary(analyses)

        # Verify result
        assert summary == "今天是美好的一天"
        mock_anthropic_client.messages.create.assert_called_once()

    def test_synthesize_day_summary_empty_analyses(self, analyzer):
        """Test synthesizing with no analyses."""
        summary = analyzer.synthesize_day_summary([])
        assert summary == ""

    def test_synthesize_day_summary_all_errors(self, analyzer):
        """Test synthesizing when all analyses failed."""
        analyses = [
            {"analysis": "分析失败", "error": True},
            {"analysis": "分析失败", "error": True}
        ]

        summary = analyzer.synthesize_day_summary(analyses)
        assert summary == "今天没有记录到什么特别的事情。"

    def test_synthesize_day_summary_mixed_results(self, analyzer, mock_anthropic_client):
        """Test synthesizing with mixed success/error results."""
        # Configure mock response
        mock_response = Mock()
        mock_response.content = [Mock(type="text", text="综合日记")]
        mock_anthropic_client.messages.create.return_value = mock_response

        analyses = [
            {"analysis": "成功的分析", "error": False},
            {"analysis": "分析失败", "error": True},
            {"analysis": "另一个成功的分析", "error": False}
        ]

        summary = analyzer.synthesize_day_summary(analyses)

        # Should only include successful analyses
        assert summary == "综合日记"
        call_args = mock_anthropic_client.messages.create.call_args
        prompt = call_args[1]["messages"][0]["content"]
        assert "成功的分析" in prompt
        assert "另一个成功的分析" in prompt
        assert "分析失败" not in prompt
