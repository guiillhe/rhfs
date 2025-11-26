import sys
from pathlib import Path
from datetime import datetime

# Adicionar diretório raiz ao path
sys.path.insert(0, str(Path(__file__).parent.parent))

from flask import Blueprint, request, jsonify
from sqlalchemy.orm import Session
from pydantic import ValidationError


from database import SessionLocal
from services.filial_service import FilialService
from schemas.filial_schema import (
    FilialCreateSchema,
    FilialUpdateSchema,
    FilialResponseSchema
)

# Blueprint
filiais_bp = Blueprint('filiais', __name__, url_prefix='/api/filiais')

def modelo_para_dict(modelo):
    """Converte modelo SQLAlchemy para dict"""
    return {
        'id': modelo.id,
        'nome': modelo.nome,
        'cidade': modelo.cidade,
        'estado': modelo.estado.value if hasattr(modelo.estado, 'value') else modelo.estado,
        'cep': modelo.cep,
        'endereco': modelo.endereco,
        'telefone': modelo.telefone,
        'email': modelo.email,
        'ativo': modelo.ativo,
        'data_criacao': modelo.data_criacao.isoformat() if modelo.data_criacao else None,
        'data_atualizacao': modelo.data_atualizacao.isoformat() if modelo.data_atualizacao else None
    }

# ==================== CREATE ====================
@filiais_bp.route('', methods=['POST'])
def criar_filial():
    """
    Criar nova filial
    ---
    tags:
      - Filiais
    summary: Cria uma nova filial
    description: Cria uma nova filial no sistema
    parameters:
      - name: body
        in: body
        required: true
        schema:
          type: object
          required:
            - nome
            - cidade
            - estado
          properties:
            nome:
              type: string
              example: 'SP - São Paulo'
              minLength: 3
              maxLength: 255
            cidade:
              type: string
              example: 'São Paulo'
              minLength: 2
              maxLength: 255
            estado:
              type: string
              enum: [AC, AL, AP, AM, BA, CE, DF, ES, GO, MA, MT, MS, MG, PA, PB, PR, PE, PI, RJ, RN, RS, RO, RR, SC, SP, SE, TO]
              example: 'SP'
            cep:
              type: string
              example: '01311-100'
              pattern: '^\d{5}-?\d{3}$'
            endereco:
              type: string
              example: 'Av. Paulista, 1000'
              maxLength: 500
            telefone:
              type: string
              example: '(11) 3000-0000'
              pattern: '^\(\d{2}\)\s\d{4,5}-\d{4}$'
            email:
              type: string
              example: 'sp@company.com'
    responses:
      201:
        description: Filial criada com sucesso
        schema:
          type: object
          properties:
            id:
              type: integer
              example: 1
            nome:
              type: string
              example: 'SP - São Paulo'
            cidade:
              type: string
              example: 'São Paulo'
            estado:
              type: string
              example: 'SP'
            cep:
              type: string
            endereco:
              type: string
            telefone:
              type: string
            email:
              type: string
            ativo:
              type: boolean
              example: true
            data_criacao:
              type: string
              format: date-time
            data_atualizacao:
              type: string
              format: date-time
      400:
        description: Validação falhou
        schema:
          type: object
          properties:
            erro:
              type: string
              example: 'Validação falhou'
            detalhes:
              type: array
      409:
        description: Filial com esse nome já existe
        schema:
          type: object
          properties:
            erro:
              type: string
              example: 'Filial com esse nome já existe'
      500:
        description: Erro interno do servidor
    """
    db = SessionLocal()
    try:
        dados = request.get_json()
        
        if not dados:
            return jsonify({"erro": "Corpo da requisição vazio"}), 400
        
        # Validação Pydantic
        filial_schema = FilialCreateSchema(**dados)
        
        # Criar via service
        filial = FilialService.criar_filial(db, filial_schema)
        
        return jsonify(modelo_para_dict(filial)), 201
    
    except ValidationError as e:
        return jsonify({
            "erro": "Validação falhou",
            "detalhes": e.errors()
        }), 400
    
    except ValueError as e:
        return jsonify({"erro": str(e)}), 409
    
    except Exception as e:
        return jsonify({"erro": f"Erro ao criar filial: {str(e)}"}), 500
    
    finally:
        db.close()

# ==================== READ - Um ====================
@filiais_bp.route('/<int:filial_id>', methods=['GET'])
def obter_filial(filial_id):
    """
    Obter filial por ID
    ---
    tags:
      - Filiais
    summary: Obtém uma filial pelo ID
    description: Retorna os detalhes de uma filial específica
    parameters:
      - name: filial_id
        in: path
        type: integer
        required: true
        example: 1
    responses:
      200:
        description: Filial encontrada
        schema:
          type: object
          properties:
            id:
              type: integer
              example: 1
            nome:
              type: string
            cidade:
              type: string
            estado:
              type: string
            cep:
              type: string
            endereco:
              type: string
            telefone:
              type: string
            email:
              type: string
            ativo:
              type: boolean
            data_criacao:
              type: string
              format: date-time
            data_atualizacao:
              type: string
              format: date-time
      404:
        description: Filial não encontrada
        schema:
          type: object
          properties:
            erro:
              type: string
              example: "Filial 1 não encontrada"
      500:
        description: Erro interno do servidor
    """
    db = SessionLocal()
    try:
        filial = FilialService.obter_filial(db, filial_id)
        return jsonify(modelo_para_dict(filial)), 200
    
    except ValueError as e:
        return jsonify({"erro": str(e)}), 404
    
    except Exception as e:
        return jsonify({"erro": f"Erro ao obter filial: {str(e)}"}), 500
    
    finally:
        db.close()

# ==================== READ - Todos ====================
@filiais_bp.route('', methods=['GET'])
def listar_filiais():
    """
    Listar todas as filiais
    ---
    tags:
      - Filiais
    summary: Lista todas as filiais ativas
    description: Retorna uma lista paginada de todas as filiais ativas
    parameters:
      - name: skip
        in: query
        type: integer
        default: 0
        example: 0
        description: Número de registros a pular
      - name: limit
        in: query
        type: integer
        default: 100
        example: 100
        description: Número máximo de registros a retornar
    responses:
      200:
        description: Lista de filiais
        schema:
          type: object
          properties:
            total:
              type: integer
              example: 4
            skip:
              type: integer
              example: 0
            limit:
              type: integer
              example: 100
            dados:
              type: array
              items:
                type: object
                properties:
                  id:
                    type: integer
                  nome:
                    type: string
                  cidade:
                    type: string
                  estado:
                    type: string
                  cep:
                    type: string
                  endereco:
                    type: string
                  telefone:
                    type: string
                  email:
                    type: string
                  ativo:
                    type: boolean
                  data_criacao:
                    type: string
                    format: date-time
                  data_atualizacao:
                    type: string
                    format: date-time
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
            return jsonify({"erro": "skip deve ser >= 0 e limit deve ser >= 1"}), 400
        
        filiais = FilialService.listar_filiais(db, skip, limit)
        
        return jsonify({
            "total": len(filiais),
            "skip": skip,
            "limit": limit,
            "dados": [modelo_para_dict(f) for f in filiais]
        }), 200
    
    except Exception as e:
        return jsonify({"erro": f"Erro ao listar filiais: {str(e)}"}), 500
    
    finally:
        db.close()

# ==================== UPDATE ====================
@filiais_bp.route('/<int:filial_id>', methods=['PUT'])
def atualizar_filial(filial_id):
    """
    Atualizar filial
    ---
    tags:
      - Filiais
    summary: Atualiza uma filial existente
    description: Atualiza os dados de uma filial específica
    parameters:
      - name: filial_id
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
            nome:
              type: string
              example: "SP - São Paulo"
            cidade:
              type: string
              example: "São Paulo"
            estado:
              type: string
              example: "SP"
            cep:
              type: string
            endereco:
              type: string
            telefone:
              type: string
            email:
              type: string
            ativo:
              type: boolean
    responses:
      200:
        description: Filial atualizada com sucesso
        schema:
          type: object
      404:
        description: Filial não encontrada
      400:
        description: Validação falhou
      500:
        description: Erro interno do servidor
    """
    db = SessionLocal()
    try:
        dados = request.get_json()
        
        if not dados:
            return jsonify({"erro": "Corpo da requisição vazio"}), 400
        
        # Validação Pydantic
        filial_schema = FilialUpdateSchema(**dados)
        
        # Atualizar via service
        filial = FilialService.atualizar_filial(db, filial_id, filial_schema)
        
        return jsonify(modelo_para_dict(filial)), 200
    
    except ValidationError as e:
        return jsonify({
            "erro": "Validação falhou",
            "detalhes": e.errors()
        }), 400
    
    except ValueError as e:
        return jsonify({"erro": str(e)}), 404
    
    except Exception as e:
        return jsonify({"erro": f"Erro ao atualizar filial: {str(e)}"}), 500
    
    finally:
        db.close()

# ==================== DELETE ====================
@filiais_bp.route('/<int:filial_id>', methods=['DELETE'])
def deletar_filial(filial_id):
    """
    Deletar filial
    ---
    tags:
      - Filiais
    summary: Deleta uma filial (soft delete)
    description: Marca uma filial como inativa (soft delete)
    parameters:
      - name: filial_id
        in: path
        type: integer
        required: true
        example: 1
    responses:
      200:
        description: Filial deletada com sucesso
        schema:
          type: object
          properties:
            mensagem:
              type: string
              example: "Filial 1 deletada com sucesso"
      404:
        description: Filial não encontrada
      500:
        description: Erro interno do servidor
    """
    db = SessionLocal()
    try:
        resultado = FilialService.deletar_filial(db, filial_id)
        return jsonify(resultado), 200
    
    except ValueError as e:
        return jsonify({"erro": str(e)}), 404
    
    except Exception as e:
        return jsonify({"erro": f"Erro ao deletar filial: {str(e)}"}), 500
    
    finally:
        db.close()

# ==================== BONUS: Filtro por Estado ====================
@filiais_bp.route('/estado/<string:estado>', methods=['GET'])
def listar_por_estado(estado):
    """
    Listar filiais por estado
    ---
    tags:
      - Filiais
    summary: Lista filiais por estado
    description: Retorna todas as filiais de um estado específico
    parameters:
      - name: estado
        in: path
        type: string
        required: true
        example: "SP"
    responses:
      200:
        description: Lista de filiais do estado
        schema:
          type: object
          properties:
            total:
              type: integer
            estado:
              type: string
            dados:
              type: array
      500:
        description: Erro interno do servidor
    """
    db = SessionLocal()
    try:
        filiais = FilialService.listar_por_estado(db, estado.upper())
        
        if not filiais:
            return jsonify({
                "total": 0,
                "estado": estado.upper(),
                "mensagem": "Nenhuma filial encontrada",
                "dados": []
            }), 200
        
        return jsonify({
            "total": len(filiais),
            "estado": estado.upper(),
            "dados": [modelo_para_dict(f) for f in filiais]
        }), 200
    
    except Exception as e:
        return jsonify({"erro": f"Erro ao listar filiais por estado: {str(e)}"}), 500
    
    finally:
        db.close()