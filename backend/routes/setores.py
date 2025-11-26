import sys
from pathlib import Path
from datetime import datetime

# Adicionar diretório raiz ao path
sys.path.insert(0, str(Path(__file__).parent.parent))

from flask import Blueprint, request, jsonify
from pydantic import ValidationError

from database import SessionLocal
from services.setor_service import SetorService
from schemas.setor_schema import (
    SetorCreateSchema,
    SetorUpdateSchema
)

# Blueprint
setores_bp = Blueprint('setores', __name__, url_prefix='/api/setores')

def modelo_para_dict(modelo):
    """Converte modelo SQLAlchemy para dict"""
    return {
        'id': modelo.id,
        'filial_id': modelo.filial_id,
        'filial_nome': modelo.filial.nome if modelo.filial else None,
        'diretoria_id': modelo.diretoria_id,
        'diretoria_nome': modelo.diretoria.nome if modelo.diretoria else None,
        'nome': modelo.nome,
        'descricao': modelo.descricao,
        'gerente_id': modelo.gerente_id,
        'gerente_nome': modelo.gerente.nome_completo if modelo.gerente else None,
        'ativo': modelo.ativo,
        'data_criacao': modelo.data_criacao.isoformat() if modelo.data_criacao else None,
        'data_atualizacao': modelo.data_atualizacao.isoformat() if modelo.data_atualizacao else None
    }

# ==================== CREATE ====================
@setores_bp.route('', methods=['POST'])
def criar_setor():
    """
    Criar novo setor
    ---
    tags:
      - Setores
    summary: Cria um novo setor
    description: Cria um novo setor vinculado a uma diretoria
    parameters:
      - name: body
        in: body
        required: true
        schema:
          type: object
          required:
            - filial_id
            - diretoria_id
            - nome
          properties:
            filial_id:
              type: integer
              example: 1
            diretoria_id:
              type: integer
              example: 1
            nome:
              type: string
              example: Backend
            descricao:
              type: string
              example: Desenvolvimento de APIs
            gerente_id:
              type: integer
              example: 3
    responses:
      201:
        description: Setor criado com sucesso
      400:
        description: Validação falhou
      404:
        description: Filial, diretoria ou gerente não encontrado
      500:
        description: Erro interno do servidor
    """
    db = SessionLocal()
    try:
        dados = request.get_json()
        
        if not dados:
            return jsonify({"erro": "Corpo da requisição vazio"}), 400
        
        setor_schema = SetorCreateSchema(**dados)
        setor = SetorService.criar_setor(db, setor_schema)
        
        return jsonify(modelo_para_dict(setor)), 201
    
    except ValidationError as e:
        return jsonify({
            "erro": "Validação falhou",
            "detalhes": e.errors()
        }), 400
    
    except ValueError as e:
        return jsonify({"erro": str(e)}), 404
    
    except Exception as e:
        return jsonify({"erro": f"Erro ao criar setor: {str(e)}"}), 500
    
    finally:
        db.close()

# ==================== READ - Um ====================
@setores_bp.route('/<int:setor_id>', methods=['GET'])
def obter_setor(setor_id):
    """
    Obter setor por ID
    ---
    tags:
      - Setores
    summary: Obtém um setor pelo ID
    description: Retorna os detalhes de um setor específico
    parameters:
      - name: setor_id
        in: path
        type: integer
        required: true
        example: 1
    responses:
      200:
        description: Setor encontrado
      404:
        description: Setor não encontrado
      500:
        description: Erro interno do servidor
    """
    db = SessionLocal()
    try:
        setor = SetorService.obter_setor(db, setor_id)
        return jsonify(modelo_para_dict(setor)), 200
    
    except ValueError as e:
        return jsonify({"erro": str(e)}), 404
    
    except Exception as e:
        return jsonify({"erro": f"Erro ao obter setor: {str(e)}"}), 500
    
    finally:
        db.close()

# ==================== READ - Todos ====================
@setores_bp.route('', methods=['GET'])
def listar_setores():
    """
    Listar todos os setores
    ---
    tags:
      - Setores
    summary: Lista todos os setores ativos
    description: Retorna uma lista paginada de todos os setores ativos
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
        description: Lista de setores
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
        
        setores = SetorService.listar_setores(db, skip, limit)
        
        return jsonify({
            "total": len(setores),
            "skip": skip,
            "limit": limit,
            "dados": [modelo_para_dict(s) for s in setores]
        }), 200
    
    except Exception as e:
        return jsonify({"erro": f"Erro ao listar setores: {str(e)}"}), 500
    
    finally:
        db.close()

# ==================== READ - Por Diretoria ====================
@setores_bp.route('/diretoria/<int:diretoria_id>', methods=['GET'])
def listar_por_diretoria(diretoria_id):
    """
    Listar setores de uma diretoria
    ---
    tags:
      - Setores
    summary: Lista setores de uma diretoria específica
    description: Retorna todos os setores ativos de uma diretoria
    parameters:
      - name: diretoria_id
        in: path
        type: integer
        required: true
        example: 1
    responses:
      200:
        description: Lista de setores da diretoria
      404:
        description: Diretoria não encontrada
      500:
        description: Erro interno do servidor
    """
    db = SessionLocal()
    try:
        setores = SetorService.listar_por_diretoria(db, diretoria_id)
        
        return jsonify({
            "total": len(setores),
            "diretoria_id": diretoria_id,
            "dados": [modelo_para_dict(s) for s in setores]
        }), 200
    
    except ValueError as e:
        return jsonify({"erro": str(e)}), 404
    
    except Exception as e:
        return jsonify({"erro": f"Erro ao listar setores: {str(e)}"}), 500
    
    finally:
        db.close()

# ==================== READ - Por Filial ====================
@setores_bp.route('/filial/<int:filial_id>', methods=['GET'])
def listar_por_filial(filial_id):
    """
    Listar setores de uma filial
    ---
    tags:
      - Setores
    summary: Lista setores de uma filial específica
    description: Retorna todos os setores ativos de uma filial
    parameters:
      - name: filial_id
        in: path
        type: integer
        required: true
        example: 1
    responses:
      200:
        description: Lista de setores da filial
      404:
        description: Filial não encontrada
      500:
        description: Erro interno do servidor
    """
    db = SessionLocal()
    try:
        setores = SetorService.listar_por_filial(db, filial_id)
        
        return jsonify({
            "total": len(setores),
            "filial_id": filial_id,
            "dados": [modelo_para_dict(s) for s in setores]
        }), 200
    
    except ValueError as e:
        return jsonify({"erro": str(e)}), 404
    
    except Exception as e:
        return jsonify({"erro": f"Erro ao listar setores: {str(e)}"}), 500
    
    finally:
        db.close()

# ==================== UPDATE ====================
@setores_bp.route('/<int:setor_id>', methods=['PUT'])
def atualizar_setor(setor_id):
    """
    Atualizar setor
    ---
    tags:
      - Setores
    summary: Atualiza um setor existente
    description: Atualiza os dados de um setor específico
    parameters:
      - name: setor_id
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
            nome:
              type: string
              example: Backend Atualizado
            descricao:
              type: string
              example: Descrição atualizada
            gerente_id:
              type: integer
              example: 4
            ativo:
              type: boolean
              example: true
    responses:
      200:
        description: Setor atualizado com sucesso
      400:
        description: Validação falhou
      404:
        description: Setor não encontrado
      500:
        description: Erro interno do servidor
    """
    db = SessionLocal()
    try:
        dados = request.get_json()
        
        if not dados:
            return jsonify({"erro": "Corpo da requisição vazio"}), 400
        
        setor_schema = SetorUpdateSchema(**dados)
        setor = SetorService.atualizar_setor(db, setor_id, setor_schema)
        
        return jsonify(modelo_para_dict(setor)), 200
    
    except ValidationError as e:
        return jsonify({
            "erro": "Validação falhou",
            "detalhes": e.errors()
        }), 400
    
    except ValueError as e:
        return jsonify({"erro": str(e)}), 404
    
    except Exception as e:
        return jsonify({"erro": f"Erro ao atualizar setor: {str(e)}"}), 500
    
    finally:
        db.close()

# ==================== DELETE ====================
@setores_bp.route('/<int:setor_id>', methods=['DELETE'])
def deletar_setor(setor_id):
    """
    Deletar setor
    ---
    tags:
      - Setores
    summary: Deleta um setor (soft delete)
    description: Marca um setor como inativo
    parameters:
      - name: setor_id
        in: path
        type: integer
        required: true
        example: 1
    responses:
      200:
        description: Setor deletado com sucesso
      404:
        description: Setor não encontrado
      500:
        description: Erro interno do servidor
    """
    db = SessionLocal()
    try:
        resultado = SetorService.deletar_setor(db, setor_id)
        return jsonify(resultado), 200
    
    except ValueError as e:
        return jsonify({"erro": str(e)}), 404
    
    except Exception as e:
        return jsonify({"erro": f"Erro ao deletar setor: {str(e)}"}), 500
    
    finally:
        db.close()

# ==================== BONUS: Obter Gerente ====================
@setores_bp.route('/<int:setor_id>/gerente', methods=['GET'])
def obter_gerente(setor_id):
    """
    Obter gerente de um setor
    ---
    tags:
      - Setores
    summary: Retorna informações do gerente de um setor
    description: Obtém os dados do colaborador designado como gerente
    parameters:
      - name: setor_id
        in: path
        type: integer
        required: true
        example: 1
    responses:
      200:
        description: Informações do gerente
      404:
        description: Setor não encontrado
      500:
        description: Erro interno do servidor
    """
    db = SessionLocal()
    try:
        resultado = SetorService.obter_gerente(db, setor_id)
        return jsonify(resultado), 200
    
    except ValueError as e:
        return jsonify({"erro": str(e)}), 404
    
    except Exception as e:
        return jsonify({"erro": f"Erro ao obter gerente: {str(e)}"}), 500
    
    finally:
        db.close()

# ==================== BONUS: Designar Gerente ====================
@setores_bp.route('/<int:setor_id>/gerente/<int:gerente_id>', methods=['POST'])
def designar_gerente(setor_id, gerente_id):
    """
    Designar gerente para um setor
    ---
    tags:
      - Setores
    summary: Designa um colaborador como gerente
    description: Designa um colaborador como gerente de um setor
    parameters:
      - name: setor_id
        in: path
        type: integer
        required: true
        example: 1
      - name: gerente_id
        in: path
        type: integer
        required: true
        example: 5
    responses:
      200:
        description: Gerente designado com sucesso
      404:
        description: Setor ou colaborador não encontrado
      500:
        description: Erro interno do servidor
    """
    db = SessionLocal()
    try:
        setor = SetorService.designar_gerente(db, setor_id, gerente_id)
        return jsonify(modelo_para_dict(setor)), 200
    
    except ValueError as e:
        return jsonify({"erro": str(e)}), 404
    
    except Exception as e:
        return jsonify({"erro": f"Erro ao designar gerente: {str(e)}"}), 500
    
    finally:
        db.close()

# ==================== BONUS: Remover Gerente ====================
@setores_bp.route('/<int:setor_id>/gerente', methods=['DELETE'])
def remover_gerente(setor_id):
    """
    Remover gerente de um setor
    ---
    tags:
      - Setores
    summary: Remove o gerente de um setor
    description: Remove o gerente designado de um setor
    parameters:
      - name: setor_id
        in: path
        type: integer
        required: true
        example: 1
    responses:
      200:
        description: Gerente removido com sucesso
      404:
        description: Setor não encontrado
      500:
        description: Erro interno do servidor
    """
    db = SessionLocal()
    try:
        setor = SetorService.remover_gerente(db, setor_id)
        return jsonify(modelo_para_dict(setor)), 200
    
    except ValueError as e:
        return jsonify({"erro": str(e)}), 404
    
    except Exception as e:
        return jsonify({"erro": f"Erro ao remover gerente: {str(e)}"}), 500
    
    finally:
        db.close()