from flask import Flask, render_template, request, jsonify, redirect, url_for
from datetime import datetime
from config import Config
from src.analyzer import ImageAnalyzer
from src.diary_generator import DiaryGenerator
from src.storage import StorageManager
from src.logging_config import setup_logging
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_wtf.csrf import CSRFProtect
import logging

# 初始化日志系统
setup_logging(log_level=Config.LOG_LEVEL if hasattr(Config, 'LOG_LEVEL') else 'INFO')
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config.from_object(Config)

# 初始化 CSRF 保护（测试模式下禁用）
if not app.config.get('TESTING'):
    csrf = CSRFProtect(app)
else:
    csrf = None
    logger.info("CSRF protection disabled in testing mode")

# 初始化速率限制器
limiter = Limiter(
    app=app,
    key_func=get_remote_address,
    default_limits=["200 per day", "50 per hour"],
    storage_uri="memory://",
)

# 添加安全响应头
@app.after_request
def add_security_headers(response):
    """添加安全响应头"""
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'SAMEORIGIN'
    response.headers['X-XSS-Protection'] = '1; mode=block'
    response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
    return response

logger.info("Flask application starting...")

# 延迟初始化组件（用于测试和避免导入时初始化）
_analyzer = None
_generator = None
_storage = None


def get_analyzer():
    """获取 ImageAnalyzer 实例（延迟初始化）"""
    global _analyzer
    if _analyzer is None:
        _analyzer = ImageAnalyzer()
    return _analyzer


def get_generator():
    """获取 DiaryGenerator 实例（延迟初始化）"""
    global _generator
    if _generator is None:
        _generator = DiaryGenerator()
    return _generator


def get_storage():
    """获取 StorageManager 实例（延迟初始化）"""
    global _storage
    if _storage is None:
        _storage = StorageManager()
    return _storage


@app.route('/')
def index():
    """主页 - 上传界面"""
    today = datetime.now().strftime('%Y-%m-%d')
    return render_template('index.html', today=today)


@app.route('/upload', methods=['POST'])
@limiter.limit("10 per hour")  # 限制每小时最多 10 次上传
def upload():
    """处理文件上传和日记生成"""
    try:
        logger.info("Upload request received")
        # 获取日期
        date = request.form.get('date', datetime.now().strftime('%Y-%m-%d'))

        # 检查是否已存在该日期的日记
        if get_storage().diary_exists(date):
            return jsonify({
                'success': False,
                'error': f'{date} 的日记已存在，请先删除旧日记或选择其他日期'
            }), 400

        # 获取上传的文件
        files = request.files.getlist('images')
        if not files or all(f.filename == '' for f in files):
            return jsonify({
                'success': False,
                'error': '请至少上传一张图片'
            }), 400

        # 保存文件
        image_paths = []
        for file in files:
            if file and file.filename:
                try:
                    filepath = get_storage().save_uploaded_file(file, date)
                    image_paths.append(filepath)
                except ValueError as e:
                    return jsonify({
                        'success': False,
                        'error': str(e)
                    }), 400

        if not image_paths:
            return jsonify({
                'success': False,
                'error': '没有有效的图片文件'
            }), 400

        # 分析图片
        analyses = get_analyzer().analyze_multiple_images(image_paths)

        # 生成一天的总结
        day_summary = get_analyzer().synthesize_day_summary(analyses)

        # 生成完整日记
        diary_data = get_generator().generate_diary(day_summary, date, image_paths)

        # 保存日记
        get_storage().save_diary(diary_data)

        return jsonify({
            'success': True,
            'date': date,
            'redirect': url_for('view_diary', date=date)
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'生成日记时出错: {str(e)}'
        }), 500


@app.route('/diary/<date>')
def view_diary(date):
    """查看指定日期的日记"""
    diary = get_storage().get_diary_by_date(date)
    if not diary:
        return render_template('error.html', message=f'未找到 {date} 的日记'), 404

    return render_template('diary.html', diary=diary)


@app.route('/history')
def history():
    """历史记录页面"""
    diaries = get_storage().get_all_diaries()
    return render_template('history.html', diaries=diaries)


@app.route('/api/diary/<date>', methods=['DELETE'])
def delete_diary(date):
    """删除指定日期的日记"""
    if get_storage().delete_diary(date):
        return jsonify({'success': True})
    return jsonify({'success': False, 'error': '日记不存在'}), 404


@app.route('/api/diaries')
def get_diaries():
    """获取所有日记列表（API）"""
    diaries = get_storage().get_all_diaries()
    return jsonify(diaries)


@app.route('/costs')
def view_costs():
    """查看 API 成本仪表板"""
    from src.cost_tracker import get_cost_tracker
    tracker = get_cost_tracker()

    # 获取不同时间段的统计
    all_time = tracker.get_summary()
    monthly = tracker.get_summary(days=30)
    weekly = tracker.get_summary(days=7)
    daily = tracker.get_summary(days=1)

    # 检查警告
    warnings = tracker.check_warnings()

    return render_template('costs.html',
                         all_time=all_time,
                         monthly=monthly,
                         weekly=weekly,
                         daily=daily,
                         warnings=warnings)


if __name__ == '__main__':
    app.run(debug=Config.DEBUG, host='0.0.0.0', port=5000)
