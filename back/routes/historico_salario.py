import sys
from pathlib import Path
from datetime import datetime

# Adicionar diretório raiz ao path
sys.path.insert(0, str(Path(__file__).parent.parent))

from flask import Blueprint, request, jsonify
from pydantic import ValidationError

from database import SessionLocal
from services.historico_salario_service import HistoricoSalarioService
from schemas.historico_salario_schema import (
    HistoricoSalarioCreateSchema,
    HistoricoSalarioUpdateSchema
)

# Blueprint
historico_salario_bp = Blueprint('historico_salario', __name__, url_prefix='/api/historico-salario')

def modelo_para_dict(modelo):
    """Converte modelo SQLAlchemy para dict"""
    diferenca = modelo.salario_novo - modelo.salario_anterior
    percentual = HistoricoSalarioService.calcular_percentual_alteracao(
        modelo.salario_anterior,
        modelo.salario_novo
    )
    
    return {
        'id': modelo.id,
        'colaborador_id': modelo.colaborador_id,
        'colaborador_nome': modelo.colaborador.nome_completo if modelo.colaborador else None,
        'salario_anterior': modelo.salario_anterior,
        'salario_novo': modelo.salario_novo,
        'diferenca': diferenca,
        'percentual_alteracao': percentual,
        'motivo': modelo.motivo,
        'data_vigencia': modelo.data_vigencia.isoformat() if modelo.data_vigencia else None,
        'usuario_alteracao': modelo.usuario_alteracao,
        'data_criacao': modelo.data_criacao.isoformat() if modelo.data_criacao else None,
        'data_atualizacao': modelo.data_atualizacao.isoformat() if modelo.data_atualizacao else None
    }

# ==================== CREATE ====================
@historico_salario_bp.route('', methods=['POST'])
def criar_historico():
    """
    Criar novo registro de histórico salarial
    ---
    tags:
      - Histórico Salarial
    summary: Cria um novo registro de histórico salarial
    description: Registra uma alteração salarial de um colaborador
    parameters:
      - name: body
        in: body
        required: true
        schema:
          type: object
          required:
            - colaborador_id
            - salario_anterior
            - salario_novo
          properties:
            colaborador_id:
              type: integer
              example: 1
            salario_anterior:
              type: number
              example: 8000.00
            salario_novo:
              type: number
              example: 8800.00
            motivo:
              type: string
              example: Aumento por desempenho
            usuario_alteracao:
              type: string
              example: gerente_rh
    responses:
      201:
        description: Histórico criado com sucesso
      400:
        description: Validação falhou
      404:
        description: Colaborador não encontrado
      500:
        description: Erro interno do servidor
    """
    db = SessionLocal()
    try:
        dados = request.get_json()
        
        if not dados:
            return jsonify({"erro": "Corpo da requisição vazio"}), 400
        
        historico_schema = HistoricoSalarioCreateSchema(**dados)
        historico = HistoricoSalarioService.criar_historico_salario(db, historico_schema)
        
        return jsonify(modelo_para_dict(historico)), 201
    
    except ValidationError as e:
        return jsonify({
            "erro": "Validação falhou",
            "detalhes": e.errors()
        }), 400
    
    except ValueError as e:
        return jsonify({"erro": str(e)}), 404
    
    except Exception as e:
        return jsonify({"erro": f"Erro ao criar histórico: {str(e)}"}), 500
    
    finally:
        db.close()

# ==================== READ - Um ====================
@historico_salario_bp.route('/<int:historico_id>', methods=['GET'])
def obter_historico(historico_id):
    """
    Obter registro de histórico salarial por ID
    ---
    tags:
      - Histórico Salarial
    summary: Obtém um registro de histórico salarial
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
        historico = HistoricoSalarioService.obter_historico(db, historico_id)
        return jsonify(modelo_para_dict(historico)), 200
    
    except ValueError as e:
        return jsonify({"erro": str(e)}), 404
    
    except Exception as e:
        return jsonify({"erro": f"Erro ao obter histórico: {str(e)}"}), 500
    
    finally:
        db.close()

# ==================== READ - Todos ====================
@historico_salario_bp.route('', methods=['GET'])
def listar_historicos():
    """
    Listar todos os registros de histórico salarial
    ---
    tags:
      - Histórico Salarial
    summary: Lista todos os históricos salariais
    description: Retorna uma lista paginada de todos os históricos
    parameters:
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
        description: Lista de históricos
      400:
        description: Parâmetros inválidos
      500:
        description: Erro interno do servidor
    """
    db = SessionLocal()
    try:
        skip = request.args.get('skip', 0, type=int)
        limit = request.args.get('limit', 100, type=int)
        
        if skip < 0 or limit < 1:
            return jsonify({"erro": "Parâmetros inválidos"}), 400
        
        historicos = HistoricoSalarioService.listar_historicos(db, skip, limit)
        
        return jsonify({
            "total": len(historicos),
            "skip": skip,
            "limit": limit,
            "dados": [modelo_para_dict(h) for h in historicos]
        }), 200
    
    except Exception as e:
        return jsonify({"erro": f"Erro ao listar históricos: {str(e)}"}), 500
    
    finally:
        db.close()

# ==================== READ - Por Colaborador ====================
@historico_salario_bp.route('/colaborador/<int:colaborador_id>', methods=['GET'])
def listar_por_colaborador(colaborador_id):
    """
    Listar histórico salarial de um colaborador
    ---
    tags:
      - Histórico Salarial
    summary: Lista histórico salarial de um colaborador
    description: Retorna todo o histórico de alterações salariais
    parameters:
      - name: colaborador_id
        in: path
        type: integer
        required: true
        example: 1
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
        historicos = HistoricoSalarioService.listar_por_colaborador(db, colaborador_id)
        
        return jsonify({
            "total": len(historicos),
            "colaborador_id": colaborador_id,
            "dados": [modelo_para_dict(h) for h in historicos]
        }), 200
    
    except ValueError as e:
        return jsonify({"erro": str(e)}), 404
    
    except Exception as e:
        return jsonify({"erro": f"Erro ao listar históricos: {str(e)}"}), 500
    
    finally:
        db.close()

# ==================== READ - Por Usuário ====================
@historico_salario_bp.route('/usuario/<string:usuario_alteracao>', methods=['GET'])
def listar_por_usuario(usuario_alteracao):
    """
    Listar históricos por usuário que alterou
    ---
    tags:
      - Histórico Salarial
    summary: Lista históricos alterados por um usuário
    parameters:
      - name: usuario_alteracao
        in: path
        type: string
        required: true
        example: gerente_rh
    responses:
      200:
        description: Lista de históricos do usuário
      500:
        description: Erro interno do servidor
    """
    db = SessionLocal()
    try:
        historicos = HistoricoSalarioService.listar_por_usuario(db, usuario_alteracao)
        
        return jsonify({
            "total": len(historicos),
            "usuario_alteracao": usuario_alteracao,
            "dados": [modelo_para_dict(h) for h in historicos]
        }), 200
    
    except Exception as e:
        return jsonify({"erro": f"Erro ao listar históricos: {str(e)}"}), 500
    
    finally:
        db.close()

# ==================== READ - Por Período ====================
@historico_salario_bp.route('/periodo/<string:data_inicio>/<string:data_fim>', methods=['GET'])
def listar_por_periodo(data_inicio, data_fim):
    """
    Listar históricos de um período
    ---
    tags:
      - Histórico Salarial
    summary: Lista históricos dentro de um período
    parameters:
      - name: data_inicio
        in: path
        type: string
        required: true
        example: 2025-01-01
      - name: data_fim
        in: path
        type: string
        required: true
        example: 2025-12-31
    responses:
      200:
        description: Lista de históricos do período
      400:
        description: Datas inválidas
      500:
        description: Erro interno do servidor
    """
    db = SessionLocal()
    try:
        try:
            inicio = datetime.strptime(data_inicio, '%Y-%m-%d')
            fim = datetime.strptime(data_fim, '%Y-%m-%d')
        except ValueError:
            return jsonify({"erro": "Formato de data inválido (use YYYY-MM-DD)"}), 400
        
        if inicio > fim:
            return jsonify({"erro": "Data inicial não pode ser maior que data final"}), 400
        
        historicos = HistoricoSalarioService.listar_por_periodo(db, inicio, fim)
        
        return jsonify({
            "total": len(historicos),
            "periodo": {
                "inicio": data_inicio,
                "fim": data_fim
            },
            "dados": [modelo_para_dict(h) for h in historicos]
        }), 200
    
    except Exception as e:
        return jsonify({"erro": f"Erro ao listar históricos: {str(e)}"}), 500
    
    finally:
        db.close()

# ==================== UPDATE ====================
@historico_salario_bp.route('/<int:historico_id>', methods=['PUT'])
def atualizar_historico(historico_id):
    """
    Atualizar histórico salarial
    ---
    tags:
      - Histórico Salarial
    summary: Atualiza um registro de histórico salarial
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
            motivo:
              type: string
              example: Aumento revisado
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
        
        historico_schema = HistoricoSalarioUpdateSchema(**dados)
        historico = HistoricoSalarioService.atualizar_historico(db, historico_id, historico_schema)
        
        return jsonify(modelo_para_dict(historico)), 200
    
    except ValidationError as e:
        return jsonify({
            "erro": "Validação falhou",
            "detalhes": e.errors()
        }), 400
    
    except ValueError as e:
        return jsonify({"erro": str(e)}), 404
    
    except Exception as e:
        return jsonify({"erro": f"Erro ao atualizar histórico: {str(e)}"}), 500
    
    finally:
        db.close()

# ==================== DELETE ====================
@historico_salario_bp.route('/<int:historico_id>', methods=['DELETE'])
def deletar_historico(historico_id):
    """
    Deletar histórico salarial
    ---
    tags:
      - Histórico Salarial
    summary: Deleta um registro de histórico salarial
    parameters:
      - name: historico_id
        in: path
        type: integer
        required: true
        example: 1
    responses:
      200:
        description: Histórico deletado com sucesso
      404:
        description: Histórico não encontrado
      409:
        description: Não é possível deletar o único histórico
      500:
        description: Erro interno do servidor
    """
    db = SessionLocal()
    try:
        resultado = HistoricoSalarioService.deletar_historico(db, historico_id)
        return jsonify(resultado), 200
    
    except ValueError as e:
        status_code = 409 if "único histórico" in str(e) else 404
        return jsonify({"erro": str(e)}), status_code
    
    except Exception as e:
        return jsonify({"erro": f"Erro ao deletar histórico: {str(e)}"}), 500
    
    finally:
        db.close()

# ==================== BONUS: Último Histórico ====================
@historico_salario_bp.route('/colaborador/<int:colaborador_id>/ultimo', methods=['GET'])
def obter_ultimo(colaborador_id):
    """
    Obter último histórico de um colaborador
    ---
    tags:
      - Histórico Salarial
    summary: Retorna o último histórico salarial
    parameters:
      - name: colaborador_id
        in: path
        type: integer
        required: true
        example: 1
    responses:
      200:
        description: Último histórico do colaborador
      404:
        description: Colaborador ou histórico não encontrado
      500:
        description: Erro interno do servidor
    """
    db = SessionLocal()
    try:
        historico = HistoricoSalarioService.obter_ultimo_historico(db, colaborador_id)
        return jsonify(modelo_para_dict(historico)), 200
    
    except ValueError as e:
        return jsonify({"erro": str(e)}), 404
    
    except Exception as e:
        return jsonify({"erro": f"Erro ao obter histórico: {str(e)}"}), 500
    
    finally:
        db.close()

# ==================== BONUS: Estatísticas ====================
@historico_salario_bp.route('/colaborador/<int:colaborador_id>/estatisticas', methods=['GET'])
def obter_estatisticas(colaborador_id):
    """
    Obter estatísticas salariais de um colaborador
    ---
    tags:
      - Histórico Salarial
    summary: Retorna estatísticas completas de salário
    description: Evolução salarial, aumentos, reduções e percentuais
    parameters:
      - name: colaborador_id
        in: path
        type: integer
        required: true
        example: 1
    responses:
      200:
        description: Estatísticas do colaborador
      404:
        description: Colaborador ou histórico não encontrado
      500:
        description: Erro interno do servidor
    """
    db = SessionLocal()
    try:
        resultado = HistoricoSalarioService.obter_estatisticas_salarial(db, colaborador_id)
        return jsonify(resultado), 200
    
    except ValueError as e:
        return jsonify({"erro": str(e)}), 404
    
    except Exception as e:
        return jsonify({"erro": f"Erro ao obter estatísticas: {str(e)}"}), 500
    
    finally:
        db.close()

# ==================== BONUS: Aumentos em Período ====================
@historico_salario_bp.route('/aumentos/<string:data_inicio>/<string:data_fim>', methods=['GET'])
def listar_aumentos(data_inicio, data_fim):
    """
    Listar apenas os aumentos de um período
    ---
    tags:
      - Histórico Salarial
    summary: Lista apenas aumentos salariais
    parameters:
      - name: data_inicio
        in: path
        type: string
        required: true
        example: 2025-01-01
      - name: data_fim
        in: path
        type: string
        required: true
        example: 2025-12-31
    responses:
      200:
        description: Lista de aumentos
      400:
        description: Datas inválidas
      500:
        description: Erro interno do servidor
    """
    db = SessionLocal()
    try:
        try:
            inicio = datetime.strptime(data_inicio, '%Y-%m-%d')
            fim = datetime.strptime(data_fim, '%Y-%m-%d')
        except ValueError:
            return jsonify({"erro": "Formato de data inválido (use YYYY-MM-DD)"}), 400
        
        if inicio > fim:
            return jsonify({"erro": "Data inicial não pode ser maior que data final"}), 400
        
        historicos = HistoricoSalarioService.listar_aumentos_periodo(db, inicio, fim)
        
        return jsonify({
            "total": len(historicos),
            "tipo": "aumentos",
            "periodo": {
                "inicio": data_inicio,
                "fim": data_fim
            },
            "dados": [modelo_para_dict(h) for h in historicos]
        }), 200
    
    except Exception as e:
        return jsonify({"erro": f"Erro ao listar aumentos: {str(e)}"}), 500
    
    finally:
        db.close()

# ==================== BONUS: Reduções em Período ====================
@historico_salario_bp.route('/reducoes/<string:data_inicio>/<string:data_fim>', methods=['GET'])
def listar_reducoes(data_inicio, data_fim):
    """
    Listar apenas as reduções de um período
    ---
    tags:
      - Histórico Salarial
    summary: Lista apenas reduções salariais
    parameters:
      - name: data_inicio
        in: path
        type: string
        required: true
        example: 2025-01-01
      - name: data_fim
        in: path
        type: string
        required: true
        example: 2025-12-31
    responses:
      200:
        description: Lista de reduções
      400:
        description: Datas inválidas
      500:
        description: Erro interno do servidor
    """
    db = SessionLocal()
    try:
        try:
            inicio = datetime.strptime(data_inicio, '%Y-%m-%d')
            fim = datetime.strptime(data_fim, '%Y-%m-%d')
        except ValueError:
            return jsonify({"erro": "Formato de data inválido (use YYYY-MM-DD)"}), 400
        
        if inicio > fim:
            return jsonify({"erro": "Data inicial não pode ser maior que data final"}), 400
        
        historicos = HistoricoSalarioService.listar_reducoes_periodo(db, inicio, fim)
        
        return jsonify({
            "total": len(historicos),
            "tipo": "reducoes",
            "periodo": {
                "inicio": data_inicio,
                "fim": data_fim
            },
            "dados": [modelo_para_dict(h) for h in historicos]
        }), 200
    
    except Exception as e:
        return jsonify({"erro": f"Erro ao listar reduções: {str(e)}"}), 500
    
    finally:
        db.close()

# ==================== BONUS: Custo da Folha ====================
@historico_salario_bp.route('/custo-folha/<string:data_inicio>/<string:data_fim>', methods=['GET'])
def obter_custo_folha(data_inicio, data_fim):
    """
    Calcular impacto financeiro no período
    ---
    tags:
      - Histórico Salarial
    summary: Calcula impacto financeiro de alterações salariais
    description: Retorna total gasto com aumentos, reduções e saldo
    parameters:
      - name: data_inicio
        in: path
        type: string
        required: true
        example: 2025-01-01
      - name: data_fim
        in: path
        type: string
        required: true
        example: 2025-12-31
    responses:
      200:
        description: Análise de impacto financeiro
      400:
        description: Datas inválidas
      500:
        description: Erro interno do servidor
    """
    db = SessionLocal()
    try:
        try:
            inicio = datetime.strptime(data_inicio, '%Y-%m-%d')
            fim = datetime.strptime(data_fim, '%Y-%m-%d')
        except ValueError:
            return jsonify({"erro": "Formato de data inválido (use YYYY-MM-DD)"}), 400
        
        if inicio > fim:
            return jsonify({"erro": "Data inicial não pode ser maior que data final"}), 400
        
        resultado = HistoricoSalarioService.obter_custo_folha_periodo(db, inicio, fim)
        return jsonify(resultado), 200
    
    except Exception as e:
        return jsonify({"erro": f"Erro ao calcular custo: {str(e)}"}), 500
    
    finally:
        db.close()