"""
Tests for the DiaryGenerator class.
"""
import pytest
from unittest.mock import Mock, patch
from src.diary_generator import DiaryGenerator


class TestDiaryGenerator:
    """Test suite for DiaryGenerator."""

    @pytest.fixture
    def generator(self, mock_anthropic_client):
        """Create a DiaryGenerator instance with mocked API client."""
        with patch('src.diary_generator.anthropic.Anthropic') as mock_anthropic:
            mock_anthropic.return_value = mock_anthropic_client
            generator = DiaryGenerator()
            generator.client = mock_anthropic_client
            return generator

    def test_generate_title(self, generator, mock_anthropic_client):
        """Test generating a diary title."""
        # Configure mock response
        mock_response = Mock()
        mock_response.content = [Mock(type="text", text="快乐的一天")]
        mock_anthropic_client.messages.create.return_value = mock_response

        # Generate title
        title = generator.generate_title("今天去公园玩了")

        # Verify result
        assert title == "快乐的一天"
        mock_anthropic_client.messages.create.assert_called_once()

    def test_generate_title_with_whitespace(self, generator, mock_anthropic_client):
        """Test that generated title is stripped of whitespace."""
        # Configure mock response with extra whitespace
        mock_response = Mock()
        mock_response.content = [Mock(type="text", text="  快乐的一天  \n")]
        mock_anthropic_client.messages.create.return_value = mock_response

        title = generator.generate_title("今天去公园玩了")

        assert title == "快乐的一天"

    def test_generate_title_fallback(self, generator, mock_anthropic_client):
        """Test fallback when title generation fails."""
        # Configure mock to return empty content
        mock_response = Mock()
        mock_response.content = []
        mock_anthropic_client.messages.create.return_value = mock_response

        title = generator.generate_title("今天去公园玩了")

        assert title == "我的一天"

    def test_extract_mood(self, generator, mock_anthropic_client):
        """Test extracting mood keywords."""
        # Configure mock response
        mock_response = Mock()
        mock_response.content = [Mock(type="text", text="开心, 兴奋, 好奇")]
        mock_anthropic_client.messages.create.return_value = mock_response

        # Extract mood
        moods = generator.extract_mood("今天很开心")

        # Verify result
        assert len(moods) == 3
        assert "开心" in moods
        assert "兴奋" in moods
        assert "好奇" in moods

    def test_extract_mood_max_three(self, generator, mock_anthropic_client):
        """Test that mood extraction returns max 3 keywords."""
        # Configure mock response with more than 3 moods
        mock_response = Mock()
        mock_response.content = [Mock(type="text", text="开心, 兴奋, 好奇, 放松, 困倦")]
        mock_anthropic_client.messages.create.return_value = mock_response

        moods = generator.extract_mood("今天很开心")

        # Should only return first 3
        assert len(moods) == 3

    def test_extract_mood_fallback(self, generator, mock_anthropic_client):
        """Test fallback when mood extraction fails."""
        # Configure mock to return empty content
        mock_response = Mock()
        mock_response.content = []
        mock_anthropic_client.messages.create.return_value = mock_response

        moods = generator.extract_mood("今天很开心")

        assert moods == ["开心"]

    def test_generate_diary(self, generator, mock_anthropic_client):
        """Test generating a complete diary."""
        # Configure mock responses
        mock_response_title = Mock()
        mock_response_title.content = [Mock(type="text", text="美好的一天")]

        mock_response_mood = Mock()
        mock_response_mood.content = [Mock(type="text", text="开心, 兴奋")]

        mock_anthropic_client.messages.create.side_effect = [
            mock_response_title,
            mock_response_mood
        ]

        # Generate diary
        diary_data = generator.generate_diary(
            day_summary="今天去公园玩了",
            date="2024-03-23",
            image_paths=["test1.jpg", "test2.jpg"]
        )

        # Verify result structure
        assert diary_data["date"] == "2024-03-23"
        assert diary_data["title"] == "美好的一天"
        assert diary_data["content"] == "今天去公园玩了"
        assert diary_data["mood"] == ["开心", "兴奋"]
        assert diary_data["images"] == ["test1.jpg", "test2.jpg"]
        assert "created_at" in diary_data

        # Verify API was called twice (title + mood)
        assert mock_anthropic_client.messages.create.call_count == 2
