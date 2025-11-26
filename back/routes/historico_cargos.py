from flask import Blueprint, request, jsonify
from database import SessionLocal
from services.historico_cargo_service import HistoricoCargoService
from schemas.historico_cargo_schema import (
    HistoricoCargoCreateSchema,
    HistoricoCargoUpdateSchema,
    MotivoAlteracaoCargo
)
from pydantic import ValidationError
from datetime import datetime

# Blueprint
historico_cargos_bp = Blueprint('historico_cargos', __name__, url_prefix='/api/historico-cargos')

def modelo_para_dict(historico):
    """Converte modelo HistoricoCargo para dict com informações completas"""
    tempo_cargo_anterior = None
    if historico.data_saida and historico.data_inicio:
        tempo_cargo_anterior = HistoricoCargoService.calcular_tempo_cargo(
            historico.data_inicio, 
            historico.data_saida
        )
    
    return {
        'id': historico.id,
        'colaborador_id': historico.colaborador_id,
        'colaborador_nome': historico.colaborador.nome_completo if historico.colaborador else None,
        'cargo_anterior_id': historico.cargo_anterior_id,
        'cargo_anterior_nome': historico.cargo_anterior.nome if historico.cargo_anterior else None,
        'cargo_novo_id': historico.cargo_novo_id,
        'cargo_novo_nome': historico.cargo_novo.nome if historico.cargo_novo else None,
        'data_inicio': historico.data_inicio.isoformat() if historico.data_inicio else None,
        'data_saida': historico.data_saida.isoformat() if historico.data_saida else None,
        'tempo_cargo_anterior': tempo_cargo_anterior,
        'motivo': historico.motivo,
        'usuario_alteracao': historico.usuario_alteracao,
        'data_criacao': historico.data_criacao.isoformat() if historico.data_criacao else None,
        'data_atualizacao': historico.data_atualizacao.isoformat() if historico.data_atualizacao else None
    }

# ==================== CREATE ====================
@historico_cargos_bp.route('', methods=['POST'])
def criar_historico():
    """
    Criar novo registro no histórico de cargos
    ---
    tags:
      - Histórico de Cargos
    summary: Cria um novo registro de histórico de cargo
    description: Registra uma movimentação de cargo de um colaborador
    parameters:
      - name: body
        in: body
        required: true
        schema:
          type: object
          required:
            - colaborador_id
            - cargo_novo_id
          properties:
            colaborador_id:
              type: integer
              example: 1
            cargo_anterior_id:
              type: integer
              example: 2
            cargo_novo_id:
              type: integer
              example: 3
            data_inicio:
              type: string
              format: date-time
              example: "2024-01-15T00:00:00Z"
            motivo:
              type: string
              enum: [promocao, reajuste, transferencia, demissao, contratacao, outro]
              example: promocao
            usuario_alteracao:
              type: string
              example: gerente_rh
    responses:
      201:
        description: Histórico criado com sucesso
      400:
        description: Validação falhou
      404:
        description: Colaborador ou cargo não encontrado
      500:
        description: Erro interno do servidor
    """
    db = SessionLocal()
    try:
        dados = request.get_json()
        
        if not dados:
            return jsonify({"erro": "Corpo da requisição vazio"}), 400
        
        historico_schema = HistoricoCargoCreateSchema(**dados)
        historico = HistoricoCargoService.criar_historico_cargo(db, historico_schema)
        
        return jsonify(modelo_para_dict(historico)), 201
        
    except ValidationError as e:
        return jsonify({"erro": "Validação falhou", "detalhes": e.errors()}), 400
    except ValueError as e:
        return jsonify({"erro": str(e)}), 404
    except Exception as e:
        return jsonify({"erro": f"Erro ao criar histórico: {str(e)}"}), 500
    finally:
        db.close()

# ==================== READ - Por ID ====================
@historico_cargos_bp.route('/<int:historico_id>', methods=['GET'])
def obter_historico(historico_id):
    """
    Obter registro de histórico de cargo por ID
    ---
    tags:
      - Histórico de Cargos
    summary: Obtém um registro de histórico de cargo
    parameters:
      - name: historico_id
        in: path
        type: integer
        required: true
        example: 1
    responses:
      200:
        description: Histórico encontrado
      404:
        description: Histórico não encontrado
      500:
        description: Erro interno do servidor
    """
    db = SessionLocal()
    try:
        historico = HistoricoCargoService.obter_historico_por_id(db, historico_id)
        return jsonify(modelo_para_dict(historico)), 200
    except ValueError as e:
        return jsonify({"erro": str(e)}), 404
    except Exception as e:
        return jsonify({"erro": f"Erro ao obter histórico: {str(e)}"}), 500
    finally:
        db.close()

# ==================== READ - Por Colaborador ====================
@historico_cargos_bp.route('/colaborador/<int:colaborador_id>', methods=['GET'])
def listar_historico_colaborador(colaborador_id):
    """
    Listar histórico de cargos de um colaborador
    ---
    tags:
      - Histórico de Cargos
    summary: Lista histórico de cargos de um colaborador
    description: Retorna todo o histórico de movimentações de cargo
    parameters:
      - name: colaborador_id
        in: path
        type: integer
        required: true
        example: 1
      - name: skip
        in: query
        type: integer
        default: 0
      - name: limit
        in: query
        type: integer
        default: 100
    responses:
      200:
        description: Lista de históricos do colaborador
      404:
        description: Colaborador não encontrado
      500:
        description: Erro interno do servidor
    """
    db = SessionLocal()
    try:
        skip = request.args.get('skip', 0, type=int)
        limit = request.args.get('limit', 100, type=int)
        
        if skip < 0 or limit < 1:
            return jsonify({"erro": "Parâmetros inválidos"}), 400
        
        historicos = HistoricoCargoService.listar_historicos_colaborador(db, colaborador_id, skip, limit)
        
        return jsonify({
            "colaborador_id": colaborador_id,
            "total": len(historicos),
            "skip": skip,
            "limit": limit,
            "dados": [modelo_para_dict(h) for h in historicos]
        }), 200
    except ValueError as e:
        return jsonify({"erro": str(e)}), 404
    except Exception as e:
        return jsonify({"erro": f"Erro ao listar históricos: {str(e)}"}), 500
    finally:
        db.close()

# ==================== READ - Cargo Atual ====================
@historico_cargos_bp.route('/colaborador/<int:colaborador_id>/atual', methods=['GET'])
def obter_cargo_atual(colaborador_id):
    """
    Obter cargo atual do colaborador
    ---
    tags:
      - Histórico de Cargos
    summary: Obtém o cargo atual do colaborador
    parameters:
      - name: colaborador_id
        in: path
        type: integer
        required: true
        example: 1
    responses:
      200:
        description: Cargo atual encontrado
      404:
        description: Cargo atual não encontrado
      500:
        description: Erro interno do servidor
    """
    db = SessionLocal()
    try:
        historico_atual = HistoricoCargoService.obter_cargo_atual_colaborador(db, colaborador_id)
        
        if not historico_atual:
            return jsonify({"erro": "Nenhum cargo ativo encontrado para o colaborador"}), 404
        
        return jsonify(modelo_para_dict(historico_atual)), 200
    except ValueError as e:
        return jsonify({"erro": str(e)}), 404
    except Exception as e:
        return jsonify({"erro": f"Erro ao obter cargo atual: {str(e)}"}), 500
    finally:
        db.close()

# ==================== UPDATE ====================
@historico_cargos_bp.route('/<int:historico_id>', methods=['PUT'])
def atualizar_historico(historico_id):
    """
    Atualizar histórico de cargo
    ---
    tags:
      - Histórico de Cargos
    summary: Atualiza um registro de histórico de cargo
    description: Permite atualizar campos não críticos
    parameters:
      - name: historico_id
        in: path
        type: integer
        required: true
        example: 1
      - name: body
        in: body
        required: true
        schema:
          type: object
          properties:
            data_saida:
              type: string
              format: date-time
              example: "2024-01-15T00:00:00Z"
            motivo:
              type: string
              enum: [promocao, reajuste, transferencia, demissao, contratacao, outro]
              example: promocao
            usuario_alteracao:
              type: string
              example: diretor_rh
    responses:
      200:
        description: Histórico atualizado com sucesso
      400:
        description: Validação falhou
      404:
        description: Histórico não encontrado
      500:
        description: Erro interno do servidor
    """
    db = SessionLocal()
    try:
        dados = request.get_json()
        
        if not dados:
            return jsonify({"erro": "Corpo da requisição vazio"}), 400
        
        historico_schema = HistoricoCargoUpdateSchema(**dados)
        historico = HistoricoCargoService.atualizar_historico(db, historico_id, historico_schema)
        
        return jsonify(modelo_para_dict(historico)), 200
        
    except ValidationError as e:
        return jsonify({"erro": "Validação falhou", "detalhes": e.errors()}), 400
    except ValueError as e:
        return jsonify({"erro": str(e)}), 404
    except Exception as e:
        return jsonify({"erro": f"Erro ao atualizar histórico: {str(e)}"}), 500
    finally:
        db.close()

# ==================== READ - Por Período ====================
@historico_cargos_bp.route('/periodo', methods=['GET'])
def listar_por_periodo():
    """
    Listar históricos por período
    ---
    tags:
      - Histórico de Cargos
    summary: Lista históricos dentro de um período
    parameters:
      - name: data_inicio
        in: query
        type: string
        format: date
        required: true
        example: "2024-01-01"
      - name: data_fim
        in: query
        type: string
        format: date
        required: true
        example: "2024-12-31"
      - name: skip
        in: query
        type: integer
        default: 0
      - name: limit
        in: query
        type: integer
        default: 100
    responses:
      200:
        description: Lista de históricos do período
      400:
        description: Parâmetros inválidos
      500:
        description: Erro interno do servidor
    """
    db = SessionLocal()
    try:
        data_inicio_str = request.args.get('data_inicio')
        data_fim_str = request.args.get('data_fim')
        skip = request.args.get('skip', 0, type=int)
        limit = request.args.get('limit', 100, type=int)
        
        if not data_inicio_str or not data_fim_str:
            return jsonify({"erro": "Parâmetros data_inicio e data_fim são obrigatórios"}), 400
        
        # Converter datas
        data_inicio = datetime.strptime(data_inicio_str, '%Y-%m-%d')
        data_fim = datetime.strptime(data_fim_str, '%Y-%m-%d')
        
        if data_inicio > data_fim:
            return jsonify({"erro": "data_inicio não pode ser maior que data_fim"}), 400
        
        historicos = HistoricoCargoService.listar_historicos_por_periodo(
            db, data_inicio, data_fim, skip, limit
        )
        
        return jsonify({
            "data_inicio": data_inicio_str,
            "data_fim": data_fim_str,
            "total": len(historicos),
            "skip": skip,
            "limit": limit,
            "dados": [modelo_para_dict(h) for h in historicos]
        }), 200
    except ValueError as e:
        return jsonify({"erro": "Formato de data inválido (use YYYY-MM-DD)"}), 400
    except Exception as e:
        return jsonify({"erro": f"Erro ao listar históricos: {str(e)}"}), 500
    finally:
        db.close()

# ==================== BONUS: Estatísticas de Carreira ====================
@historico_cargos_bp.route('/colaborador/<int:colaborador_id>/estatisticas', methods=['GET'])
def obter_estatisticas_carreira(colaborador_id):
    """
    Obter estatísticas de carreira de um colaborador
    ---
    tags:
      - Histórico de Cargos
    summary: Retorna estatísticas completas de carreira
    description: Evolução de carreira, promoções, transferências e tempo
    parameters:
      - name: colaborador_id
        in: path
        type: integer
        required: true
        example: 1
    responses:
      200:
        description: Estatísticas de carreira
      404:
        description: Colaborador ou histórico não encontrado
      500:
        description: Erro interno do servidor
    """
    db = SessionLocal()
    try:
        resultado = HistoricoCargoService.obter_estatisticas_carreira(db, colaborador_id)
        return jsonify(resultado), 200
    except ValueError as e:
        return jsonify({"erro": str(e)}), 404
    except Exception as e:
        return jsonify({"erro": f"Erro ao obter estatísticas: {str(e)}"}), 500
    finally:
        db.close()

# ==================== BONUS: Promoções em Período ====================
@historico_cargos_bp.route('/promocoes/<string:data_inicio>/<string:data_fim>', methods=['GET'])
def listar_promocoes_periodo(data_inicio, data_fim):
    """
    Listar apenas as promoções de um período
    ---
    tags:
      - Histórico de Cargos
    summary: Lista apenas promoções no período
    parameters:
      - name: data_inicio
        in: path
        type: string
        required: true
        example: 2024-01-01
      - name: data_fim
        in: path
        type: string
        required: true
        example: 2024-12-31
    responses:
      200:
        description: Lista de promoções
      400:
        description: Datas inválidas
      500:
        description: Erro interno do servidor
    """
    db = SessionLocal()
    try:
        inicio = datetime.strptime(data_inicio, '%Y-%m-%d')
        fim = datetime.strptime(data_fim, '%Y-%m-%d')
        
        if inicio > fim:
            return jsonify({"erro": "Data inicial não pode ser maior que data final"}), 400
        
        promocoes = HistoricoCargoService.listar_promocoes_por_periodo(db, inicio, fim)
        
        return jsonify({
            "total": len(promocoes),
            "tipo": "promocoes",
            "periodo": {
                "inicio": data_inicio,
                "fim": data_fim
            },
            "dados": [modelo_para_dict(p) for p in promocoes]
        }), 200
    except ValueError as e:
        return jsonify({"erro": "Formato de data inválido (use YYYY-MM-DD)"}), 400
    except Exception as e:
        return jsonify({"erro": f"Erro ao listar promoções: {str(e)}"}), 500
    finally:
        db.close()

# ==================== HEALTH CHECK ====================
@historico_cargos_bp.route('/health', methods=['GET'])
def health_check():
    """
    Health check para a API de histórico de cargos
    ---
    tags:
      - Histórico de Cargos
    summary: Health check do serviço
    responses:
      200:
        description: Serviço saudável
    """
    return jsonify({"status": "healthy", "service": "historico_cargos", "timestamp": datetime.utcnow().isoformat()}), 200