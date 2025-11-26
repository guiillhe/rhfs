from flask import Flask, jsonify
from flask_cors import CORS
from flasgger import Swagger
from config import config
import os

def create_app(config_name='development'):
    """Factory para criar aplicação Flask com Swagger"""
    app = Flask(__name__)
    
    # Configuração
    app.config.from_object(config[config_name])
    
    # CORS
    CORS(app, origins=app.config['CORS_ORIGINS'])
    
    # Swagger/OpenAPI
    swagger = Swagger(app, template={
        'swagger': '2.0',
        'info': {
            'title': 'Headcount Dashboard API',
            'version': '1.0.0',
            'description': 'API para análise de headcount - Eletran',
            'contact': {
                'name': 'Eletran RH',
                'email': 'rh@eletran.com'
            }
        },
        'host': 'localhost:5000',
        'basePath': '/api',
        'schemes': ['http', 'https']
    })
    
    # Criar pasta uploads
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    
    # Registrar blueprints
    from routes.dashboards import dashboard_bp
    from routes.uploads import upload_bp
    from routes.filiais import filiais_bp
    from routes.diretorias import diretorias_bp
    from routes.setores import setores_bp
    from routes.cargos import cargos_bp
    from routes.colaboradores import colaboradores_bp
    from routes.historico_salario import historico_salario_bp
    from routes.historico_cargos import historico_cargos_bp

    
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(upload_bp)
    app.register_blueprint(filiais_bp)
    app.register_blueprint(diretorias_bp)
    app.register_blueprint(setores_bp)
    app.register_blueprint(cargos_bp)
    app.register_blueprint(colaboradores_bp)
    app.register_blueprint(historico_salario_bp)
    app.register_blueprint(historico_cargos_bp)
    # ========== ROTAS DE DOCUMENTAÇÃO ==========
    
    @app.route('/', methods=['GET'])
    def home():
        """
        Home da API com links para documentação
        """
        return jsonify({
            'mensagem': '📊 Bem-vindo à API de Headcount Dashboard - Eletran',
            'versao': '1.0.0',
            'documentacao': {
                'swagger': 'http://localhost:5000/apidocs',
                'swagger_json': 'http://localhost:5000/swagger.json'
            },
            'endpoints': {
                'health': 'GET /health',
                'metricas': 'GET /api/dashboards/metricas',
                'filtros': 'GET /api/dashboards/filtros',
                'graficos': {
                    'diretoria': 'GET /api/dashboards/grafico/diretoria',
                    'status': 'GET /api/dashboards/grafico/status',
                    'cargos': 'GET /api/dashboards/grafico/cargos',
                    'senioridade': 'GET /api/dashboards/senioridade'
                },
                'dados': {
                    'colaboradores': 'GET /api/dashboards/colaboradores',
                    'upload': 'POST /api/uploads/arquivo',
                    'status_upload': 'GET /api/uploads/status'
                }
            }
        }), 200
    
    @app.route('/health', methods=['GET'])
    def health():
        """
        Verificar status da API
        ---
        tags:
          - Health
        responses:
          200:
            description: API está funcionando
            schema:
              type: object
              properties:
                status:
                  type: string
                  example: "ok"
                timestamp:
                  type: string
                  example: "2024-01-15T10:30:00Z"
        """
        from datetime import datetime
        return jsonify({
            'status': 'ok',
            'timestamp': datetime.utcnow().isoformat(),
            'version': '1.0.0'
        }), 200
    
    return app

if __name__ == '__main__':
    app = create_app(os.getenv('FLASK_ENV', 'development'))
    app.run(debug=True, host='0.0.0.0', port=5000)