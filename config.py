import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Anthropic API
    ANTHROPIC_API_KEY = os.getenv('ANTHROPIC_API_KEY')
    API_BASE_URL = os.getenv('API_BASE_URL', None)  # 支持自定义 API 端点

    # Flask
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    FLASK_ENV = os.getenv('FLASK_ENV', 'development')
    DEBUG = os.getenv('FLASK_DEBUG', 'True') == 'True'

    # Upload settings
    UPLOAD_FOLDER = 'static/uploads'
    RAW_FOLDER = 'data/raw'
    DIARY_FOLDER = 'data/diaries'
    MAX_CONTENT_LENGTH = int(os.getenv('MAX_CONTENT_LENGTH', 16 * 1024 * 1024))  # 16MB
    ALLOWED_EXTENSIONS = {'jpg', 'jpeg', 'png', 'gif', 'mp4', 'mov'}

    # Model settings
    MODEL = 'claude-opus-4-6'
    MAX_TOKENS = 4096

    @staticmethod
    def allowed_file(filename):
        return '.' in filename and \
               filename.rsplit('.', 1)[1].lower() in Config.ALLOWED_EXTENSIONS
