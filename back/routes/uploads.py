from flask import Blueprint, request, jsonify
from werkzeug.utils import secure_filename
import os
from services.headcount_service import HeadcountService

upload_bp = Blueprint('uploads', __name__, url_prefix='/api/uploads')

service = HeadcountService()

ALLOWED_EXTENSIONS = {'xlsx', 'xls'}
UPLOAD_FOLDER = 'uploads'

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@upload_bp.route('/arquivo', methods=['POST'])
def upload_arquivo():
    """
    Fazer upload de arquivo Excel com dados de headcount
    ---
    tags:
      - Uploads
    parameters:
      - name: file
        in: formData
        type: file
        required: true
        description: Arquivo Excel (.xlsx ou .xls)
    responses:
      200:
        description: Upload realizado com sucesso
        schema:
          type: object
          properties:
            success:
              type: boolean
            message:
              type: string
              example: "Arquivo carregado com sucesso"
            registros:
              type: integer
              example: 150
      400:
        description: Erro na validação
      500:
        description: Erro no servidor
    """
    try:
        if 'file' not in request.files:
            return jsonify({
                'success': False,
                'error': 'Nenhum arquivo enviado'
            }), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({
                'success': False,
                'error': 'Arquivo vazio'
            }), 400
        
        if not allowed_file(file.filename):
            return jsonify({
                'success': False,
                'error': 'Formato não permitido. Use .xlsx ou .xls'
            }), 400
        
        filename = secure_filename(file.filename)
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        file.save(filepath)
        
        sucesso, mensagem, total = service.carregar_arquivo(filepath)
        
        if sucesso:
            return jsonify({
                'success': True,
                'message': mensagem,
                'registros': total
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': mensagem
            }), 400
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@upload_bp.route('/status', methods=['GET'])
def upload_status():
    """
    Verificar status do arquivo carregado
    ---
    tags:
      - Uploads
    responses:
      200:
        description: Status do upload
        schema:
          type: object
          properties:
            success:
              type: boolean
            loaded:
              type: boolean
            registros:
              type: integer
    """
    try:
        if service.df is None:
            return jsonify({
                'success': False,
                'loaded': False
            }), 200
        
        return jsonify({
            'success': True,
            'loaded': True,
            'registros': len(service.df)
        }), 200
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500