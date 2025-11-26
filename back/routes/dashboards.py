from flask import Blueprint, request, jsonify
from services.headcount_service import HeadcountService

dashboard_bp = Blueprint('dashboards', __name__, url_prefix='/api/dashboards')

service = HeadcountService()

@dashboard_bp.route('/metricas', methods=['GET'])
def get_metricas():
    """
    Retorna métricas-chave de headcount
    ---
    tags:
      - Dashboards
    parameters:
      - name: diretoria
        in: query
        type: string
        description: Filtrar por diretoria
        required: false
      - name: setor
        in: query
        type: string
        description: Filtrar por setor
        required: false
    responses:
      200:
        description: Métricas retornadas com sucesso
        schema:
          type: object
          properties:
            success:
              type: boolean
            data:
              type: object
              properties:
                headcount_total:
                  type: integer
                  example: 150
                colaboradores_ativos:
                  type: integer
                  example: 130
                vagas_abertas:
                  type: integer
                  example: 20
                taxa_ocupacao:
                  type: number
                  example: 86.7
                tempo_medio_empresa:
                  type: number
                  example: 5.2
                diretorias:
                  type: integer
                  example: 5
                setores:
                  type: integer
                  example: 12
                cargos:
                  type: integer
                  example: 45
      500:
        description: Erro no servidor
    """
    try:
        filtro_diretoria = request.args.get('diretoria')
        filtro_setor = request.args.get('setor')
        
        metricas = service.get_metricas(filtro_diretoria, filtro_setor)
        
        return jsonify({
            'success': True,
            'data': metricas
        }), 200
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@dashboard_bp.route('/grafico/diretoria', methods=['GET'])
def grafico_diretoria():
    """
    Retorna dados para gráfico de headcount por diretoria
    ---
    tags:
      - Gráficos
    parameters:
      - name: diretoria
        in: query
        type: string
        description: Filtrar por diretoria
        required: false
      - name: setor
        in: query
        type: string
        description: Filtrar por setor
        required: false
    responses:
      200:
        description: Dados do gráfico
        schema:
          type: object
          properties:
            success:
              type: boolean
            data:
              type: array
              items:
                type: object
                properties:
                  diretoria:
                    type: string
                    example: "TI"
                  quantidade:
                    type: integer
                    example: 45
    """
    try:
        dados = service.get_grafico_diretoria()
        return jsonify({
            'success': True,
            'data': dados
        }), 200
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@dashboard_bp.route('/grafico/status', methods=['GET'])
def grafico_status():
    """
    Retorna dados para gráfico de ativos vs vagas
    ---
    tags:
      - Gráficos
    responses:
      200:
        description: Distribuição de status
        schema:
          type: object
          properties:
            success:
              type: boolean
            data:
              type: array
              items:
                type: object
                properties:
                  status:
                    type: string
                    example: "Colaboradores Ativos"
                  quantidade:
                    type: integer
                    example: 130
                  percentual:
                    type: number
                    example: 86.7
    """
    try:
        dados = service.get_grafico_status()
        return jsonify({
            'success': True,
            'data': dados
        }), 200
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@dashboard_bp.route('/grafico/cargos', methods=['GET'])
def grafico_cargos():
    """
    Retorna top 10 cargos com mais colaboradores
    ---
    tags:
      - Gráficos
    parameters:
      - name: limite
        in: query
        type: integer
        default: 10
        description: Número máximo de cargos
        required: false
    responses:
      200:
        description: Top cargos
        schema:
          type: object
          properties:
            success:
              type: boolean
            data:
              type: array
              items:
                type: object
                properties:
                  cargo:
                    type: string
                    example: "Dev Senior"
                  quantidade:
                    type: integer
                    example: 8
    """
    try:
        limite = request.args.get('limite', 10, type=int)
        dados = service.get_top_cargos(limite)
        return jsonify({
            'success': True,
            'data': dados
        }), 200
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@dashboard_bp.route('/senioridade', methods=['GET'])
def senioridade():
    """
    Retorna distribuição por senioridade
    ---
    tags:
      - Dashboards
    responses:
      200:
        description: Distribuição por senioridade
        schema:
          type: object
          properties:
            success:
              type: boolean
            data:
              type: array
              items:
                type: object
                properties:
                  senioridade:
                    type: string
                    example: "0-1 ano"
                  quantidade:
                    type: integer
                    example: 15
                  percentual:
                    type: number
                    example: 11.5
    """
    try:
        dados = service.get_senioridade()
        return jsonify({
            'success': True,
            'data': dados
        }), 200
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@dashboard_bp.route('/colaboradores', methods=['GET'])
def colaboradores():
    """
    Lista colaboradores com paginação e filtros
    ---
    tags:
      - Dados
    parameters:
      - name: pagina
        in: query
        type: integer
        default: 1
        description: Número da página
      - name: por_pagina
        in: query
        type: integer
        default: 50
        description: Registros por página
      - name: diretoria
        in: query
        type: string
        description: Filtrar por diretoria
      - name: setor
        in: query
        type: string
        description: Filtrar por setor
      - name: status
        in: query
        type: array
        items:
          type: string
          enum: ['ativo', 'vaga']
        description: Filtrar por status
    responses:
      200:
        description: Lista de colaboradores
        schema:
          type: object
          properties:
            success:
              type: boolean
            data:
              type: object
              properties:
                data:
                  type: array
                  items:
                    type: object
                total:
                  type: integer
                pagina:
                  type: integer
                por_pagina:
                  type: integer
                total_paginas:
                  type: integer
    """
    try:
        pagina = request.args.get('pagina', 1, type=int)
        por_pagina = request.args.get('por_pagina', 50, type=int)
        filtro_diretoria = request.args.get('diretoria')
        filtro_setor = request.args.get('setor')
        filtro_status = request.args.getlist('status')
        
        dados = service.get_colaboradores(
            filtro_diretoria,
            filtro_setor,
            filtro_status or ['ativo', 'vaga'],
            pagina,
            por_pagina
        )
        
        return jsonify({
            'success': True,
            'data': dados
        }), 200
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@dashboard_bp.route('/filtros', methods=['GET'])
def get_filtros():
    """
    Retorna opções de filtros disponíveis
    ---
    tags:
      - Dados
    responses:
      200:
        description: Opções de filtros
        schema:
          type: object
          properties:
            success:
              type: boolean
            data:
              type: object
              properties:
                diretorias:
                  type: array
                  items:
                    type: string
                setores:
                  type: array
                  items:
                    type: string
                status:
                  type: array
                  items:
                    type: string
    """
    try:
        opcoes = service.get_opcoes_filtro()
        return jsonify({
            'success': True,
            'data': opcoes
        }), 200
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500