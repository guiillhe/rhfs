import sys
from pathlib import Path
from datetime import datetime

# Adicionar diretório raiz ao path
sys.path.insert(0, str(Path(__file__).parent.parent))

from flask import Blueprint, request, jsonify
from pydantic import ValidationError

from database import SessionLocal
from services.cargo_service import CargoService
from schemas.cargo_schema import (
    CargoCreateSchema,
    CargoUpdateSchema
)

# Blueprint
cargos_bp = Blueprint('cargos', __name__, url_prefix='/api/cargos')

def modelo_para_dict(modelo):
    """Converte modelo SQLAlchemy para dict"""
    return {
        'id': modelo.id,
        'filial_id': modelo.filial_id,
        'filial_nome': modelo.filial.nome if modelo.filial else None,
        'diretoria_id': modelo.diretoria_id,
        'diretoria_nome': modelo.diretoria.nome if modelo.diretoria else None,
        'setor_id': modelo.setor_id,
        'setor_nome': modelo.setor.nome if modelo.setor else None,
        'nome': modelo.nome,
        'descricao': modelo.descricao,
        'cbo': modelo.cbo,
        'quantidade_prevista': modelo.quantidade_prevista,
        'salario_minimo': modelo.salario_minimo,
        'salario_maximo': modelo.salario_maximo,
        'ativo': modelo.ativo,
        'data_criacao': modelo.data_criacao.isoformat() if modelo.data_criacao else None,
        'data_atualizacao': modelo.data_atualizacao.isoformat() if modelo.data_atualizacao else None
    }

# ==================== CREATE ====================
@cargos_bp.route('', methods=['POST'])
def criar_cargo():
    """
    Criar novo cargo
    ---
    tags:
      - Cargos
    summary: Cria um novo cargo
    description: Cria um novo cargo vinculado a um setor
    parameters:
      - name: body
        in: body
        required: true
        schema:
          type: object
          required:
            - filial_id
            - diretoria_id
            - setor_id
            - nome
          properties:
            filial_id:
              type: integer
              example: 1
            diretoria_id:
              type: integer
              example: 1
            setor_id:
              type: integer
              example: 1
            nome:
              type: string
              example: Desenvolvedor Sênior Backend
            descricao:
              type: string
              example: Desenvolvimento de APIs em Python
            cbo:
              type: string
              example: 2161-05
            quantidade_prevista:
              type: integer
              example: 3
            salario_minimo:
              type: number
              example: 8000.00
            salario_maximo:
              type: number
              example: 12000.00
    responses:
      201:
        description: Cargo criado com sucesso
      400:
        description: Validação falhou
      404:
        description: Filial, diretoria ou setor não encontrado
      500:
        description: Erro interno do servidor
    """
    db = SessionLocal()
    try:
        dados = request.get_json()
        
        if not dados:
            return jsonify({"erro": "Corpo da requisição vazio"}), 400
        
        cargo_schema = CargoCreateSchema(**dados)
        cargo = CargoService.criar_cargo(db, cargo_schema)
        
        return jsonify(modelo_para_dict(cargo)), 201
    
    except ValidationError as e:
        return jsonify({
            "erro": "Validação falhou",
            "detalhes": e.errors()
        }), 400
    
    except ValueError as e:
        return jsonify({"erro": str(e)}), 404
    
    except Exception as e:
        return jsonify({"erro": f"Erro ao criar cargo: {str(e)}"}), 500
    
    finally:
        db.close()

# ==================== READ - Um ====================
@cargos_bp.route('/<int:cargo_id>', methods=['GET'])
def obter_cargo(cargo_id):
    """
    Obter cargo por ID
    ---
    tags:
      - Cargos
    summary: Obtém um cargo pelo ID
    description: Retorna os detalhes de um cargo específico
    parameters:
      - name: cargo_id
        in: path
        type: integer
        required: true
        example: 1
    responses:
      200:
        description: Cargo encontrado
      404:
        description: Cargo não encontrado
      500:
        description: Erro interno do servidor
    """
    db = SessionLocal()
    try:
        cargo = CargoService.obter_cargo(db, cargo_id)
        return jsonify(modelo_para_dict(cargo)), 200
    
    except ValueError as e:
        return jsonify({"erro": str(e)}), 404
    
    except Exception as e:
        return jsonify({"erro": f"Erro ao obter cargo: {str(e)}"}), 500
    
    finally:
        db.close()

# ==================== READ - Todos ====================
@cargos_bp.route('', methods=['GET'])
def listar_cargos():
    """
    Listar todos os cargos
    ---
    tags:
      - Cargos
    summary: Lista todos os cargos ativos
    description: Retorna uma lista paginada de todos os cargos ativos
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
        description: Lista de cargos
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
        
        cargos = CargoService.listar_cargos(db, skip, limit)
        
        return jsonify({
            "total": len(cargos),
            "skip": skip,
            "limit": limit,
            "dados": [modelo_para_dict(c) for c in cargos]
        }), 200
    
    except Exception as e:
        return jsonify({"erro": f"Erro ao listar cargos: {str(e)}"}), 500
    
    finally:
        db.close()

# ==================== READ - Por Setor ====================
@cargos_bp.route('/setor/<int:setor_id>', methods=['GET'])
def listar_por_setor(setor_id):
    """
    Listar cargos de um setor
    ---
    tags:
      - Cargos
    summary: Lista cargos de um setor específico
    description: Retorna todos os cargos ativos de um setor
    parameters:
      - name: setor_id
        in: path
        type: integer
        required: true
        example: 1
    responses:
      200:
        description: Lista de cargos do setor
      404:
        description: Setor não encontrado
      500:
        description: Erro interno do servidor
    """
    db = SessionLocal()
    try:
        cargos = CargoService.listar_por_setor(db, setor_id)
        
        return jsonify({
            "total": len(cargos),
            "setor_id": setor_id,
            "dados": [modelo_para_dict(c) for c in cargos]
        }), 200
    
    except ValueError as e:
        return jsonify({"erro": str(e)}), 404
    
    except Exception as e:
        return jsonify({"erro": f"Erro ao listar cargos: {str(e)}"}), 500
    
    finally:
        db.close()

# ==================== READ - Por Diretoria ====================
@cargos_bp.route('/diretoria/<int:diretoria_id>', methods=['GET'])
def listar_por_diretoria(diretoria_id):
    """
    Listar cargos de uma diretoria
    ---
    tags:
      - Cargos
    summary: Lista cargos de uma diretoria específica
    description: Retorna todos os cargos ativos de uma diretoria
    parameters:
      - name: diretoria_id
        in: path
        type: integer
        required: true
        example: 1
    responses:
      200:
        description: Lista de cargos da diretoria
      404:
        description: Diretoria não encontrada
      500:
        description: Erro interno do servidor
    """
    db = SessionLocal()
    try:
        cargos = CargoService.listar_por_diretoria(db, diretoria_id)
        
        return jsonify({
            "total": len(cargos),
            "diretoria_id": diretoria_id,
            "dados": [modelo_para_dict(c) for c in cargos]
        }), 200
    
    except ValueError as e:
        return jsonify({"erro": str(e)}), 404
    
    except Exception as e:
        return jsonify({"erro": f"Erro ao listar cargos: {str(e)}"}), 500
    
    finally:
        db.close()

# ==================== READ - Por Filial ====================
@cargos_bp.route('/filial/<int:filial_id>', methods=['GET'])
def listar_por_filial(filial_id):
    """
    Listar cargos de uma filial
    ---
    tags:
      - Cargos
    summary: Lista cargos de uma filial específica
    description: Retorna todos os cargos ativos de uma filial
    parameters:
      - name: filial_id
        in: path
        type: integer
        required: true
        example: 1
    responses:
      200:
        description: Lista de cargos da filial
      404:
        description: Filial não encontrada
      500:
        description: Erro interno do servidor
    """
    db = SessionLocal()
    try:
        cargos = CargoService.listar_por_filial(db, filial_id)
        
        return jsonify({
            "total": len(cargos),
            "filial_id": filial_id,
            "dados": [modelo_para_dict(c) for c in cargos]
        }), 200
    
    except ValueError as e:
        return jsonify({"erro": str(e)}), 404
    
    except Exception as e:
        return jsonify({"erro": f"Erro ao listar cargos: {str(e)}"}), 500
    
    finally:
        db.close()

# ==================== READ - Por CBO ====================
@cargos_bp.route('/cbo/<string:cbo>', methods=['GET'])
def listar_por_cbo(cbo):
    """
    Listar cargos por CBO
    ---
    tags:
      - Cargos
    summary: Lista cargos por código CBO
    description: Retorna todos os cargos com um código CBO específico
    parameters:
      - name: cbo
        in: path
        type: string
        required: true
        example: 2161-05
    responses:
      200:
        description: Lista de cargos com esse CBO
      500:
        description: Erro interno do servidor
    """
    db = SessionLocal()
    try:
        cargos = CargoService.listar_por_cbo(db, cbo)
        
        return jsonify({
            "total": len(cargos),
            "cbo": cbo,
            "dados": [modelo_para_dict(c) for c in cargos]
        }), 200
    
    except Exception as e:
        return jsonify({"erro": f"Erro ao listar cargos: {str(e)}"}), 500
    
    finally:
        db.close()

# ==================== UPDATE ====================
@cargos_bp.route('/<int:cargo_id>', methods=['PUT'])
def atualizar_cargo(cargo_id):
    """
    Atualizar cargo
    ---
    tags:
      - Cargos
    summary: Atualiza um cargo existente
    description: Atualiza os dados de um cargo específico
    parameters:
      - name: cargo_id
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
            filial_id:
              type: integer
              example: 1
            diretoria_id:
              type: integer
              example: 1
            setor_id:
              type: integer
              example: 1
            nome:
              type: string
              example: Desenvolvedor Atualizado
            descricao:
              type: string
              example: Nova descrição
            cbo:
              type: string
              example: 2161-05
            quantidade_prevista:
              type: integer
              example: 5
            salario_minimo:
              type: number
              example: 9000.00
            salario_maximo:
              type: number
              example: 13000.00
            ativo:
              type: boolean
              example: true
    responses:
      200:
        description: Cargo atualizado com sucesso
      400:
        description: Validação falhou
      404:
        description: Cargo não encontrado
      500:
        description: Erro interno do servidor
    """
    db = SessionLocal()
    try:
        dados = request.get_json()
        
        if not dados:
            return jsonify({"erro": "Corpo da requisição vazio"}), 400
        
        cargo_schema = CargoUpdateSchema(**dados)
        cargo = CargoService.atualizar_cargo(db, cargo_id, cargo_schema)
        
        return jsonify(modelo_para_dict(cargo)), 200
    
    except ValidationError as e:
        return jsonify({
            "erro": "Validação falhou",
            "detalhes": e.errors()
        }), 400
    
    except ValueError as e:
        return jsonify({"erro": str(e)}), 404
    
    except Exception as e:
        return jsonify({"erro": f"Erro ao atualizar cargo: {str(e)}"}), 500
    
    finally:
        db.close()

# ==================== DELETE ====================
@cargos_bp.route('/<int:cargo_id>', methods=['DELETE'])
def deletar_cargo(cargo_id):
    """
    Deletar cargo
    ---
    tags:
      - Cargos
    summary: Deleta um cargo (soft delete)
    description: Marca um cargo como inativo
    parameters:
      - name: cargo_id
        in: path
        type: integer
        required: true
        example: 1
    responses:
      200:
        description: Cargo deletado com sucesso
      404:
        description: Cargo não encontrado
      500:
        description: Erro interno do servidor
    """
    db = SessionLocal()
    try:
        resultado = CargoService.deletar_cargo(db, cargo_id)
        return jsonify(resultado), 200
    
    except ValueError as e:
        return jsonify({"erro": str(e)}), 404
    
    except Exception as e:
        return jsonify({"erro": f"Erro ao deletar cargo: {str(e)}"}), 500
    
    finally:
        db.close()

# ==================== BONUS: Faixa Salarial ====================
@cargos_bp.route('/<int:cargo_id>/faixa-salarial', methods=['GET'])
def obter_faixa_salarial(cargo_id):
    """
    Obter faixa salarial de um cargo
    ---
    tags:
      - Cargos
    summary: Retorna a faixa salarial de um cargo
    description: Obtém salário mínimo, máximo e diferença
    parameters:
      - name: cargo_id
        in: path
        type: integer
        required: true
        example: 1
    responses:
      200:
        description: Faixa salarial do cargo
      404:
        description: Cargo não encontrado
      500:
        description: Erro interno do servidor
    """
    db = SessionLocal()
    try:
        resultado = CargoService.obter_faixa_salarial(db, cargo_id)
        return jsonify(resultado), 200
    
    except ValueError as e:
        return jsonify({"erro": str(e)}), 404
    
    except Exception as e:
        return jsonify({"erro": f"Erro ao obter faixa salarial: {str(e)}"}), 500
    
    finally:
        db.close()

# ==================== BONUS: Cargos por Faixa Salarial ====================
@cargos_bp.route('/faixa-salarial/<float:salario_min>/<float:salario_max>', methods=['GET'])
def listar_por_faixa_salarial(salario_min, salario_max):
    """
    Listar cargos por faixa salarial
    ---
    tags:
      - Cargos
    summary: Lista cargos dentro de uma faixa salarial
    description: Retorna cargos com salário dentro da faixa especificada
    parameters:
      - name: salario_min
        in: path
        type: number
        required: true
        example: 5000.00
      - name: salario_max
        in: path
        type: number
        required: true
        example: 10000.00
    responses:
      200:
        description: Lista de cargos na faixa salarial
      500:
        description: Erro interno do servidor
    """
    db = SessionLocal()
    try:
        if salario_min < 0 or salario_max < 0 or salario_min > salario_max:
            return jsonify({"erro": "Faixa salarial inválida"}), 400
        
        cargos = CargoService.listar_cargos_por_faixa_salarial(db, salario_min, salario_max)
        
        return jsonify({
            "total": len(cargos),
            "faixa_salarial": {
                "minimo": salario_min,
                "maximo": salario_max
            },
            "dados": [modelo_para_dict(c) for c in cargos]
        }), 200
    
    except Exception as e:
        return jsonify({"erro": f"Erro ao listar cargos: {str(e)}"}), 500
    
    finally:
        db.close()

# ==================== BONUS: Vagas Disponíveis ====================
@cargos_bp.route('/<int:cargo_id>/vagas', methods=['GET'])
def obter_vagas_disponiveis(cargo_id):
    """
    Obter vagas disponíveis de um cargo
    ---
    tags:
      - Cargos
    summary: Retorna informações sobre vagas disponíveis
    description: Mostra quantidade de vagas previstas, ocupadas e disponíveis
    parameters:
      - name: cargo_id
        in: path
        type: integer
        required: true
        example: 1
    responses:
      200:
        description: Informações sobre vagas
      404:
        description: Cargo não encontrado
      500:
        description: Erro interno do servidor
    """
    db = SessionLocal()
    try:
        resultado = CargoService.obter_vagas_disponiveis(db, cargo_id)
        return jsonify(resultado), 200
    
    except ValueError as e:
        return jsonify({"erro": str(e)}), 404
    
    except Exception as e:
        return jsonify({"erro": f"Erro ao obter vagas: {str(e)}"}), 500
    
    finally:
        db.close()