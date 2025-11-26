import sys
from pathlib import Path
from datetime import datetime

# Adicionar diretório raiz ao path
sys.path.insert(0, str(Path(__file__).parent.parent))

from flask import Blueprint, request, jsonify
from pydantic import ValidationError

from database import SessionLocal
from services.diretoria_service import DiretoriaService
from schemas.diretoria_schema import (
    DiretoriaCreateSchema,
    DiretoriaUpdateSchema
)

# Blueprint
diretorias_bp = Blueprint('diretorias', __name__, url_prefix='/api/diretorias')

def modelo_para_dict(modelo):
    """Converte modelo SQLAlchemy para dict"""
    return {
        'id': modelo.id,
        'filial_id': modelo.filial_id,
        'filial_nome': modelo.filial.nome if modelo.filial else None,
        'nome': modelo.nome,
        'descricao': modelo.descricao,
        'diretor_id': modelo.diretor_id,
        'diretor_nome': modelo.diretor.nome_completo if modelo.diretor else None,
        'ativo': modelo.ativo,
        'data_criacao': modelo.data_criacao.isoformat() if modelo.data_criacao else None,
        'data_atualizacao': modelo.data_atualizacao.isoformat() if modelo.data_atualizacao else None
    }

# ==================== CREATE ====================
@diretorias_bp.route('', methods=['POST'])
def criar_diretoria():
    """
    Criar nova diretoria
    ---
    tags:
      - Diretorias
    summary: Cria uma nova diretoria
    description: Cria uma nova diretoria vinculada a uma filial
    parameters:
      - name: body
        in: body
        required: true
        schema:
          type: object
          required:
            - filial_id
            - nome
          properties:
            filial_id:
              type: integer
              example: 1
              description: ID da filial
            nome:
              type: string
              example: Diretoria de Tecnologia
              minLength: 3
              maxLength: 255
            descricao:
              type: string
              example: Responsável por TI e Desenvolvimento
              maxLength: 1000
            diretor_id:
              type: integer
              example: 1
              description: ID do colaborador que será diretor
    responses:
      201:
        description: Diretoria criada com sucesso
      400:
        description: Validação falhou
      404:
        description: Filial ou diretor não encontrado
      500:
        description: Erro interno do servidor
    """
    db = SessionLocal()
    try:
        dados = request.get_json()
        
        if not dados:
            return jsonify({"erro": "Corpo da requisição vazio"}), 400
        
        diretoria_schema = DiretoriaCreateSchema(**dados)
        diretoria = DiretoriaService.criar_diretoria(db, diretoria_schema)
        
        return jsonify(modelo_para_dict(diretoria)), 201
    
    except ValidationError as e:
        return jsonify({
            "erro": "Validação falhou",
            "detalhes": e.errors()
        }), 400
    
    except ValueError as e:
        return jsonify({"erro": str(e)}), 404
    
    except Exception as e:
        return jsonify({"erro": f"Erro ao criar diretoria: {str(e)}"}), 500
    
    finally:
        db.close()

# ==================== READ - Um ====================
@diretorias_bp.route('/<int:diretoria_id>', methods=['GET'])
def obter_diretoria(diretoria_id):
    """
    Obter diretoria por ID
    ---
    tags:
      - Diretorias
    summary: Obtém uma diretoria pelo ID
    description: Retorna os detalhes de uma diretoria específica
    parameters:
      - name: diretoria_id
        in: path
        type: integer
        required: true
        example: 1
    responses:
      200:
        description: Diretoria encontrada
      404:
        description: Diretoria não encontrada
      500:
        description: Erro interno do servidor
    """
    db = SessionLocal()
    try:
        diretoria = DiretoriaService.obter_diretoria(db, diretoria_id)
        return jsonify(modelo_para_dict(diretoria)), 200
    
    except ValueError as e:
        return jsonify({"erro": str(e)}), 404
    
    except Exception as e:
        return jsonify({"erro": f"Erro ao obter diretoria: {str(e)}"}), 500
    
    finally:
        db.close()

# ==================== READ - Todos ====================
@diretorias_bp.route('', methods=['GET'])
def listar_diretorias():
    """
    Listar todas as diretorias
    ---
    tags:
      - Diretorias
    summary: Lista todas as diretorias ativas
    description: Retorna uma lista paginada de todas as diretorias ativas
    parameters:
      - name: skip
        in: query
        type: integer
        default: 0
        description: Número de registros a pular
      - name: limit
        in: query
        type: integer
        default: 100
        description: Número máximo de registros a retornar
    responses:
      200:
        description: Lista de diretorias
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
        
        diretorias = DiretoriaService.listar_diretorias(db, skip, limit)
        
        return jsonify({
            "total": len(diretorias),
            "skip": skip,
            "limit": limit,
            "dados": [modelo_para_dict(d) for d in diretorias]
        }), 200
    
    except Exception as e:
        return jsonify({"erro": f"Erro ao listar diretorias: {str(e)}"}), 500
    
    finally:
        db.close()

# ==================== READ - Por Filial ====================
@diretorias_bp.route('/filial/<int:filial_id>', methods=['GET'])
def listar_por_filial(filial_id):
    """
    Listar diretorias de uma filial
    ---
    tags:
      - Diretorias
    summary: Lista diretorias de uma filial específica
    description: Retorna todas as diretorias ativas de uma filial
    parameters:
      - name: filial_id
        in: path
        type: integer
        required: true
        example: 1
    responses:
      200:
        description: Lista de diretorias da filial
      404:
        description: Filial não encontrada
      500:
        description: Erro interno do servidor
    """
    db = SessionLocal()
    try:
        diretorias = DiretoriaService.listar_por_filial(db, filial_id)
        
        return jsonify({
            "total": len(diretorias),
            "filial_id": filial_id,
            "dados": [modelo_para_dict(d) for d in diretorias]
        }), 200
    
    except ValueError as e:
        return jsonify({"erro": str(e)}), 404
    
    except Exception as e:
        return jsonify({"erro": f"Erro ao listar diretorias: {str(e)}"}), 500
    
    finally:
        db.close()

# ==================== UPDATE ====================
@diretorias_bp.route('/<int:diretoria_id>', methods=['PUT'])
def atualizar_diretoria(diretoria_id):
    """
    Atualizar diretoria
    ---
    tags:
      - Diretorias
    summary: Atualiza uma diretoria existente
    description: Atualiza os dados de uma diretoria específica
    parameters:
      - name: diretoria_id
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
            nome:
              type: string
              example: Diretoria Atualizada
            descricao:
              type: string
              example: Nova descrição
            diretor_id:
              type: integer
              example: 2
            ativo:
              type: boolean
              example: true
    responses:
      200:
        description: Diretoria atualizada com sucesso
      400:
        description: Validação falhou
      404:
        description: Diretoria não encontrada
      500:
        description: Erro interno do servidor
    """
    db = SessionLocal()
    try:
        dados = request.get_json()
        
        if not dados:
            return jsonify({"erro": "Corpo da requisição vazio"}), 400
        
        diretoria_schema = DiretoriaUpdateSchema(**dados)
        diretoria = DiretoriaService.atualizar_diretoria(db, diretoria_id, diretoria_schema)
        
        return jsonify(modelo_para_dict(diretoria)), 200
    
    except ValidationError as e:
        return jsonify({
            "erro": "Validação falhou",
            "detalhes": e.errors()
        }), 400
    
    except ValueError as e:
        return jsonify({"erro": str(e)}), 404
    
    except Exception as e:
        return jsonify({"erro": f"Erro ao atualizar diretoria: {str(e)}"}), 500
    
    finally:
        db.close()

# ==================== DELETE ====================
@diretorias_bp.route('/<int:diretoria_id>', methods=['DELETE'])
def deletar_diretoria(diretoria_id):
    """
    Deletar diretoria
    ---
    tags:
      - Diretorias
    summary: Deleta uma diretoria (soft delete)
    description: Marca uma diretoria como inativa
    parameters:
      - name: diretoria_id
        in: path
        type: integer
        required: true
        example: 1
    responses:
      200:
        description: Diretoria deletada com sucesso
      404:
        description: Diretoria não encontrada
      500:
        description: Erro interno do servidor
    """
    db = SessionLocal()
    try:
        resultado = DiretoriaService.deletar_diretoria(db, diretoria_id)
        return jsonify(resultado), 200
    
    except ValueError as e:
        return jsonify({"erro": str(e)}), 404
    
    except Exception as e:
        return jsonify({"erro": f"Erro ao deletar diretoria: {str(e)}"}), 500
    
    finally:
        db.close()

# ==================== BONUS: Obter Diretor ====================
@diretorias_bp.route('/<int:diretoria_id>/diretor', methods=['GET'])
def obter_diretor(diretoria_id):
    """
    Obter diretor de uma diretoria
    ---
    tags:
      - Diretorias
    summary: Retorna informações do diretor de uma diretoria
    description: Obtém os dados do colaborador designado como diretor
    parameters:
      - name: diretoria_id
        in: path
        type: integer
        required: true
        example: 1
    responses:
      200:
        description: Informações do diretor
      404:
        description: Diretoria não encontrada
      500:
        description: Erro interno do servidor
    """
    db = SessionLocal()
    try:
        resultado = DiretoriaService.obter_diretor(db, diretoria_id)
        return jsonify(resultado), 200
    
    except ValueError as e:
        return jsonify({"erro": str(e)}), 404
    
    except Exception as e:
        return jsonify({"erro": f"Erro ao obter diretor: {str(e)}"}), 500
    
    finally:
        db.close()

# ==================== BONUS: Designar Diretor ====================
@diretorias_bp.route('/<int:diretoria_id>/diretor/<int:diretor_id>', methods=['POST'])
def designar_diretor(diretoria_id, diretor_id):
    """
    Designar diretor para uma diretoria
    ---
    tags:
      - Diretorias
    summary: Designa um colaborador como diretor
    description: Designa um colaborador como diretor de uma diretoria
    parameters:
      - name: diretoria_id
        in: path
        type: integer
        required: true
        example: 1
      - name: diretor_id
        in: path
        type: integer
        required: true
        example: 5
    responses:
      200:
        description: Diretor designado com sucesso
      404:
        description: Diretoria ou colaborador não encontrado
      500:
        description: Erro interno do servidor
    """
    db = SessionLocal()
    try:
        diretoria = DiretoriaService.designar_diretor(db, diretoria_id, diretor_id)
        return jsonify(modelo_para_dict(diretoria)), 200
    
    except ValueError as e:
        return jsonify({"erro": str(e)}), 404
    
    except Exception as e:
        return jsonify({"erro": f"Erro ao designar diretor: {str(e)}"}), 500
    
    finally:
        db.close()

# ==================== BONUS: Remover Diretor ====================
@diretorias_bp.route('/<int:diretoria_id>/diretor', methods=['DELETE'])
def remover_diretor(diretoria_id):
    """
    Remover diretor de uma diretoria
    ---
    tags:
      - Diretorias
    summary: Remove o diretor de uma diretoria
    description: Remove o diretor designado de uma diretoria
    parameters:
      - name: diretoria_id
        in: path
        type: integer
        required: true
        example: 1
    responses:
      200:
        description: Diretor removido com sucesso
      404:
        description: Diretoria não encontrada
      500:
        description: Erro interno do servidor
    """
    db = SessionLocal()
    try:
        diretoria = DiretoriaService.remover_diretor(db, diretoria_id)
        return jsonify(modelo_para_dict(diretoria)), 200
    
    except ValueError as e:
        return jsonify({"erro": str(e)}), 404
    
    except Exception as e:
        return jsonify({"erro": f"Erro ao remover diretor: {str(e)}"}), 500
    
    finally:
        db.close()