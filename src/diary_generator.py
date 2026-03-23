import anthropic
from datetime import datetime
from typing import List, Dict, Any
from config import Config


class DiaryGenerator:
    """生成狗狗日记"""

    def __init__(self):
        self.client = anthropic.Anthropic(api_key=Config.ANTHROPIC_API_KEY)

    def generate_title(self, content: str) -> str:
        """根据日记内容生成标题"""
        prompt = f"""请为以下狗狗日记生成一个简短、有趣的标题（5-10个字）：

{content}

只返回标题，不要其他内容。用中文回答。"""

        response = self.client.messages.create(
            model=Config.MODEL,
            max_tokens=100,
            messages=[{"role": "user", "content": prompt}]
        )

        title = next(
            (block.text for block in response.content if block.type == "text"),
            "我的一天"
        ).strip()

        return title

    def extract_mood(self, content: str) -> List[str]:
        """从日记内容中提取情绪标签"""
        prompt = f"""请从以下狗狗日记中提取 2-3 个情绪关键词（如：开心、兴奋、困倦、好奇、放松等）：

{content}

只返回情绪词，用逗号分隔，不要其他内容。用中文回答。"""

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
        return moods[:3]  # 最多3个

    def generate_diary(
        self,
        day_summary: str,
        date: str,
        image_paths: List[str]
    ) -> Dict[str, Any]:
        """生成完整的日记数据"""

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

        return diary_data
