import anthropic
import logging
from datetime import datetime
from typing import List, Dict, Any
from config import Config
from src.utils import retry_with_backoff, APIError
from src.cost_tracker import get_cost_tracker

logger = logging.getLogger(__name__)
cost_tracker = get_cost_tracker()


class DiaryGenerator:
    """生成狗狗日记"""

    def __init__(self):
        # 支持自定义 API 端点（用于第三方服务）
        client_kwargs = {
            'api_key': Config.ANTHROPIC_API_KEY,
            'timeout': 60.0  # 60 秒超时
        }
        if Config.API_BASE_URL:
            client_kwargs['base_url'] = Config.API_BASE_URL
            logger.info(f"Using custom API base URL: {Config.API_BASE_URL}")

        self.client = anthropic.Anthropic(**client_kwargs)

    @retry_with_backoff(
        max_retries=3,
        initial_delay=1.0,
        exceptions=(anthropic.APIError, anthropic.APITimeoutError)
    )
    def generate_title(self, content: str) -> str:
        """根据日记内容生成标题（带重试逻辑）"""
        prompt = f"""请为以下狗狗日记生成一个简短、有趣的标题（5-10个字）：

{content}

只返回标题，不要其他内容。用中文回答。"""

        try:
            response = self.client.messages.create(
                model=Config.MODEL,
                max_tokens=100,
                messages=[{"role": "user", "content": prompt}]
            )

            title = next(
                (block.text for block in response.content if block.type == "text"),
                "我的一天"
            ).strip()

            # 追踪 API 成本
            cost_tracker.track_api_call(
                operation="generate_title",
                input_tokens=response.usage.input_tokens,
                output_tokens=response.usage.output_tokens
            )

            logger.info(f"Generated title: {title}")
            return title

        except anthropic.APIError as e:
            logger.error(f"API error generating title: {str(e)}")
            raise APIError(f"API 调用失败: {str(e)}") from e
        except Exception as e:
            logger.error(f"Unexpected error generating title: {str(e)}")
            raise

    @retry_with_backoff(
        max_retries=3,
        initial_delay=1.0,
        exceptions=(anthropic.APIError, anthropic.APITimeoutError)
    )
    def extract_mood(self, content: str) -> List[str]:
        """从日记内容中提取情绪标签（带重试逻辑）"""
        prompt = f"""请从以下狗狗日记中提取 2-3 个情绪关键词（如：开心、兴奋、困倦、好奇、放松等）：

{content}

只返回情绪词，用逗号分隔，不要其他内容。用中文回答。"""

        try:
            response = self.client.messages.create(
                model=Config.MODEL,
                max_tokens=50,
                messages=[{"role": "user", "content": prompt}]
            )

            mood_text = next(
                (block.text for block in response.content if block.type == "text"),
                "开心"
            ).strip()

            # 分割并清理
            moods = [m.strip() for m in mood_text.split(',') if m.strip()]

            # 追踪 API 成本
            cost_tracker.track_api_call(
                operation="extract_mood",
                input_tokens=response.usage.input_tokens,
                output_tokens=response.usage.output_tokens
            )

            logger.info(f"Extracted moods: {moods}")
            return moods[:3]  # 最多3个

        except anthropic.APIError as e:
            logger.error(f"API error extracting mood: {str(e)}")
            raise APIError(f"API 调用失败: {str(e)}") from e
        except Exception as e:
            logger.error(f"Unexpected error extracting mood: {str(e)}")
            raise

    def generate_diary(
        self,
        day_summary: str,
        date: str,
        image_paths: List[str]
    ) -> Dict[str, Any]:
        """生成完整的日记数据"""
        try:
            # 生成标题
            title = self.generate_title(day_summary)

            # 提取情绪
            mood = self.extract_mood(day_summary)

            # 构建日记数据
            diary_data = {
                "date": date,
                "title": title,
                "content": day_summary,
                "mood": mood,
                "images": image_paths,
                "created_at": datetime.now().isoformat()
            }

            logger.info(f"Successfully generated diary for {date}")
            return diary_data

        except Exception as e:
            logger.error(f"Failed to generate diary for {date}: {str(e)}")
            raise
