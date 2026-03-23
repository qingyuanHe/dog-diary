import anthropic
import base64
import logging
from pathlib import Path
from typing import List, Dict, Any
from config import Config
from src.utils import retry_with_backoff, APIError
from src.cost_tracker import get_cost_tracker

logger = logging.getLogger(__name__)
cost_tracker = get_cost_tracker()


class ImageAnalyzer:
    """使用 Claude API 分析狗狗图片"""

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

    def _encode_image(self, image_path: str) -> tuple[str, str]:
        """将图片编码为 base64"""
        path = Path(image_path)
        with open(path, 'rb') as f:
            image_data = base64.standard_b64encode(f.read()).decode('utf-8')

        # 确定 MIME 类型
        ext = path.suffix.lower()
        mime_types = {
            '.jpg': 'image/jpeg',
            '.jpeg': 'image/jpeg',
            '.png': 'image/png',
            '.gif': 'image/gif'
        }
        media_type = mime_types.get(ext, 'image/jpeg')

        return image_data, media_type

    @retry_with_backoff(
        max_retries=3,
        initial_delay=1.0,
        exceptions=(anthropic.APIError, anthropic.APITimeoutError)
    )
    def analyze_image(self, image_path: str) -> Dict[str, Any]:
        """分析单张图片（带重试逻辑）"""
        try:
            image_data, media_type = self._encode_image(image_path)

            prompt = """你是一只狗狗，正在回顾自己的一天。请根据这张照片，描述你看到了什么、做了什么、感受如何。

注意：
1. 用第一人称（我）
2. 关注情绪和感受（开心、好奇、困倦、兴奋等）
3. 注意环境细节（阳光、气味的暗示、人的表情等）
4. 保持狗狗的视角和思维方式
5. 用简短的段落描述，不要太长

请用中文回答。"""

            response = self.client.messages.create(
                model=Config.MODEL,
                max_tokens=1024,
                messages=[{
                    "role": "user",
                    "content": [
                        {
                            "type": "image",
                            "source": {
                                "type": "base64",
                                "media_type": media_type,
                                "data": image_data
                            }
                        },
                        {"type": "text", "text": prompt}
                    ]
                }]
            )

            # 提取文本内容
            text_content = next(
                (block.text for block in response.content if block.type == "text"),
                ""
            )

            # 追踪 API 成本
            cost_tracker.track_api_call(
                operation="analyze_image",
                input_tokens=response.usage.input_tokens,
                output_tokens=response.usage.output_tokens,
                metadata={"image_path": image_path}
            )

            return {
                "image_path": image_path,
                "analysis": text_content,
                "usage": {
                    "input_tokens": response.usage.input_tokens,
                    "output_tokens": response.usage.output_tokens
                }
            }

        except anthropic.APIError as e:
            logger.error(f"API error analyzing image {image_path}: {str(e)}")
            raise APIError(f"API 调用失败: {str(e)}") from e
        except Exception as e:
            logger.error(f"Unexpected error analyzing image {image_path}: {str(e)}")
            raise

    def analyze_multiple_images(self, image_paths: List[str]) -> List[Dict[str, Any]]:
        """分析多张图片"""
        results = []
        for image_path in image_paths:
            try:
                result = self.analyze_image(image_path)
                results.append(result)
                logger.info(f"Successfully analyzed image: {image_path}")
            except Exception as e:
                logger.error(f"Failed to analyze image {image_path}: {str(e)}")
                results.append({
                    "image_path": image_path,
                    "analysis": f"分析失败: {str(e)}",
                    "error": True
                })
        return results

    @retry_with_backoff(
        max_retries=3,
        initial_delay=1.0,
        exceptions=(anthropic.APIError, anthropic.APITimeoutError)
    )
    def synthesize_day_summary(self, analyses: List[Dict[str, Any]]) -> str:
        """综合多个时间点的分析，生成一天的总结（带重试逻辑）"""
        if not analyses:
            return ""

        # 构建综合提示
        observations = []
        for i, analysis in enumerate(analyses, 1):
            if not analysis.get('error'):
                observations.append(f"时刻 {i}:\n{analysis['analysis']}")

        if not observations:
            return "今天没有记录到什么特别的事情。"

        prompt = f"""你是一只狗狗，正在回顾自己的一天。以下是你在不同时刻的观察和感受：

{chr(10).join(observations)}

请将这些片段整合成一篇连贯的日记，描述你这一天的经历和感受。注意：
1. 保持第一人称（我）
2. 突出情绪变化和重要时刻
3. 用狗狗的视角和语气
4. 保持自然流畅，不要简单罗列
5. 控制在 200-300 字左右

请用中文回答。"""

        try:
            response = self.client.messages.create(
                model=Config.MODEL,
                max_tokens=1024,
                messages=[{"role": "user", "content": prompt}]
            )

            result = next(
                (block.text for block in response.content if block.type == "text"),
                ""
            )

            # 追踪 API 成本
            cost_tracker.track_api_call(
                operation="synthesize_day_summary",
                input_tokens=response.usage.input_tokens,
                output_tokens=response.usage.output_tokens,
                metadata={"num_analyses": len(observations)}
            )

            return result

        except anthropic.APIError as e:
            logger.error(f"API error synthesizing summary: {str(e)}")
            raise APIError(f"API 调用失败: {str(e)}") from e
        except Exception as e:
            logger.error(f"Unexpected error synthesizing summary: {str(e)}")
            raise
