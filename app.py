"""
价值投资选股评分系统 - Web应用
基于本杰明·格雷厄姆价值投资理念
使用Flask构建后端API
"""

import os
import tempfile
from flask import Flask, request, jsonify, send_from_directory, render_template
from werkzeug.utils import secure_filename
import sys

# 添加当前目录到路径以便导入stock_scoring
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from stock_scoring import ValueInvestmentScorer

app = Flask(__name__)

# 配置
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'csv'}
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB

# 确保上传目录存在
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# 初始化评分器
scorer = ValueInvestmentScorer()


def allowed_file(filename):
    """检查文件扩展名是否允许"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/')
def index():
    """主页"""
    return render_template('index.html')


@app.route('/api/score', methods=['POST'])
def score_csv():
    """
    处理CSV文件上传并返回评分结果

    Request:
        - file: CSV文件

    Response:
        JSON格式，包含评分结果或错误信息
    """
    # 检查是否有文件
    if 'file' not in request.files:
        return jsonify({
            'success': False,
            'error': '没有上传文件'
        }), 400

    file = request.files['file']

    # 检查文件名
    if file.filename == '':
        return jsonify({
            'success': False,
            'error': '未选择文件'
        }), 400

    # 检查文件扩展名
    if not allowed_file(file.filename):
        return jsonify({
            'success': False,
            'error': '只支持CSV格式文件'
        }), 400

    # 检查文件大小
    file.seek(0, os.SEEK_END)
    file_size = file.tell()
    file.seek(0)

    if file_size > MAX_FILE_SIZE:
        return jsonify({
            'success': False,
            'error': f'文件大小超过限制 ({MAX_FILE_SIZE // 1024 // 1024}MB)'
        }), 400

    # 保存文件到临时位置
    filename = secure_filename(file.filename)
    temp_path = os.path.join(UPLOAD_FOLDER, filename)
    file.save(temp_path)

    try:
        # 加载并评分
        df = scorer.load_data_from_csv(temp_path)
        results = scorer.calculate_all_stocks(df)

        # 构建响应数据
        response_data = {
            'success': True,
            'results': []
        }

        for result in results:
            stock_data = {
                'stock_code': result['stock_code'],
                'stock_name': result['stock_name'],
                'total_score': result['total_score'],
                'max_score': result['max_score'],
                'investment_advice': scorer.get_investment_advice(result['total_score']),
                'is_ideal': result['is_ideal'],
                'scores': []
            }

            # 添加各项得分详情
            for key, score_info in result['scores'].items():
                stock_data['scores'].append({
                    'key': key,
                    'name': score_info['name'],
                    'score': score_info['score'],
                    'max_score': score_info['max_score'],
                    'passed': score_info['passed'],
                    'detail': score_info['detail']
                })

            response_data['results'].append(stock_data)

        return jsonify(response_data)

    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': f'处理文件时出错: {str(e)}'
        }), 500

    finally:
        # 清理临时文件
        if os.path.exists(temp_path):
            os.remove(temp_path)


@app.route('/api/export', methods=['POST'])
def export_csv():
    """
    导出评分结果为CSV

    Request:
        - results: 评分结果JSON

    Response:
        CSV文件下载
    """
    try:
        from flask import Response
        import csv
        import json

        data = request.get_json()
        results = data.get('results', [])

        # 创建临时CSV文件
        temp_file = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.csv', encoding='utf-8-sig')
        temp_path = temp_file.name

        # 写入CSV
        writer = csv.writer(temp_file)

        # 写入表头
        headers = ['股票代码', '股票名称', '总分', '投资建议', '理想情况']
        for result in results:
            for score in result['scores']:
                headers.append(score['name'])
                headers.append(f"{score['name']}_详情")

        writer.writerow(headers)

        # 写入数据
        for result in results:
            row = [
                result['stock_code'],
                result['stock_name'],
                result['total_score'],
                result['investment_advice'],
                '是' if result['is_ideal'] else '否'
            ]

            for score in result['scores']:
                row.append(f"{score['score']}/{score['max_score']}")
                row.append(score['detail'])

            writer.writerow(row)

        temp_file.close()

        # 发送文件
        def send_file():
            with open(temp_path, 'rb') as f:
                data = f.read()
                yield data
            # 删除临时文件
            if os.path.exists(temp_path):
                os.remove(temp_path)

        response = Response(send_file(), mimetype='text/csv')
        response.headers['Content-Disposition'] = 'attachment; filename=投资评分结果.csv'
        return response

    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': f'导出文件时出错: {str(e)}'
        }), 500


@app.route('/templates/<path:filename>')
def serve_static(filename):
    """提供静态文件"""
    return send_from_directory('templates', filename)


@app.route('/static/<path:filename>')
def serve_static_files(filename):
    """提供静态文件"""
    return send_from_directory('static', filename)


@app.errorhandler(404)
def not_found(error):
    """404错误处理"""
    return jsonify({'success': False, 'error': '未找到请求的资源'}), 404


@app.errorhandler(500)
def internal_error(error):
    """500错误处理"""
    return jsonify({'success': False, 'error': '服务器内部错误'}), 500


if __name__ == '__main__':
    # 开发环境运行
    debug_mode = os.environ.get('FLASK_DEBUG', 'False').lower() == 'true'
    app.run(debug=debug_mode, host='0.0.0.0', port=int(os.environ.get('PORT', 5000)))
