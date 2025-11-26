import sys
from pathlib import Path
from datetime import datetime

# Adicionar diretório raiz ao path
sys.path.insert(0, str(Path(__file__).parent.parent))

from flask import Blueprint, request, jsonify
from pydantic import ValidationError

from database import SessionLocal
from services.colaborador_service import ColaboradorService
from schemas.colaborador_schema import (
    ColaboradorCreateSchema,
    ColaboradorUpdateSchema
)

# Blueprint
colaboradores_bp = Blueprint('colaboradores', __name__, url_prefix='/api/colaboradores')

def modelo_para_dict(modelo):
    """Converte modelo SQLAlchemy para dict"""
    return {
        'id': modelo.id,
        'cargo_id': modelo.cargo_id,
        'cargo_nome': modelo.cargo.nome if modelo.cargo else None,
        'setor_id': modelo.cargo.setor_id if modelo.cargo else None,
        'setor_nome': modelo.cargo.setor.nome if modelo.cargo and modelo.cargo.setor else None,
        'nome_completo': modelo.nome_completo,
        'documento': modelo.documento,
        'data_nascimento': modelo.data_nascimento.isoformat() if modelo.data_nascimento else None,
        'email': modelo.email,
        'telefone': modelo.telefone,
        'endereco': modelo.endereco,
        'cidade': modelo.cidade,
        'estado': modelo.estado,
        'admissao': modelo.admissao.isoformat() if modelo.admissao else None,
        'salario_atual': modelo.salario_atual,
        'status': modelo.status.value if hasattr(modelo.status, 'value') else modelo.status,
        'anos_empresa': modelo.anos_empresa,
        'senioridade': modelo.senioridade,
        'data_criacao': modelo.data_criacao.isoformat() if modelo.data_criacao else None,
        'data_atualizacao': modelo.data_atualizacao.isoformat() if modelo.data_atualizacao else None,
        'filial_id': modelo.filial_id,
        'filial_nome': modelo.filial.nome if modelo.filial else None,
        'diretoria_id': modelo.diretoria_id,
        'diretoria_nome': modelo.diretoria.nome if modelo.diretoria else None
    }

# ==================== CREATE ====================
@colaboradores_bp.route('', methods=['POST'])
def criar_colaborador():
    """
    Criar novo colaborador
    ---
    tags:
      - Colaboradores
    summary: Cria um novo colaborador
    description: Cria um novo colaborador vinculado a um cargo
    parameters:
      - name: body
        in: body
        required: true
        schema:
          type: object
          required:
            - cargo_id
            - nome_completo
            - documento
            - email
            - admissao
          properties:
            cargo_id:
              type: integer
              example: 1
            nome_completo:
              type: string
              example: João da Silva
            documento:
              type: string
              example: 12345678901
            data_nascimento:
              type: string
              format: date
              example: 1990-05-15
            email:
              type: string
              example: joao@company.com
            telefone:
              type: string
              example: 11999999999
            endereco:
              type: string
              example: Rua A, 123
            cidade:
              type: string
              example: São Paulo
            estado:
              type: string
              example: SP
            admissao:
              type: string
              format: date
              example: 2020-01-15
            salario_atual:
              type: number
              example: 8500.00
            status:
              type: string
              enum: [ativo, vaga, inativo, afastado]
              example: ativo
    responses:
      201:
        description: Colaborador criado com sucesso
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
        print('diferenca:')
        if not dados:
            return jsonify({"erro": "Corpo da requisição vazio"}), 400
        
        colaborador_schema = ColaboradorCreateSchema(**dados)
        colaborador = ColaboradorService.criar_colaborador(db, colaborador_schema)
        
        return jsonify(modelo_para_dict(colaborador)), 201
    
    except ValidationError as e:
        return jsonify({
            "erro": "Validação falhou",
            "detalhes": e.errors()
        }), 400
    
    except ValueError as e:
        return jsonify({"erro": str(e)}), 404
    
    except Exception as e:
        return jsonify({"erro": f"Erro ao criar colaborador: {str(e)}"}), 500
    
    finally:
        db.close()

# ==================== READ - Um ====================
@colaboradores_bp.route('/<int:colaborador_id>', methods=['GET'])
def obter_colaborador(colaborador_id):
    """
    Obter colaborador por ID
    ---
    tags:
      - Colaboradores
    summary: Obtém um colaborador pelo ID
    description: Retorna os detalhes de um colaborador específico
    parameters:
      - name: colaborador_id
        in: path
        type: integer
        required: true
        example: 1
    responses:
      200:
        description: Colaborador encontrado
      404:
        description: Colaborador não encontrado
      500:
        description: Erro interno do servidor
    """
    db = SessionLocal()
    try:
        colaborador = ColaboradorService.obter_colaborador(db, colaborador_id)
        return jsonify(modelo_para_dict(colaborador)), 200
    
    except ValueError as e:
        return jsonify({"erro": str(e)}), 404
    
    except Exception as e:
        return jsonify({"erro": f"Erro ao obter colaborador: {str(e)}"}), 500
    
    finally:
        db.close()

# ==================== READ - Todos ====================
@colaboradores_bp.route('', methods=['GET'])
def listar_colaboradores():
    """
    Listar todos os colaboradores
    ---
    tags:
      - Colaboradores
    summary: Lista todos os colaboradores
    description: Retorna uma lista paginada de todos os colaboradores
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
        description: Lista de colaboradores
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
        
        colaboradores = ColaboradorService.listar_colaboradores(db, skip, limit)
        
        
        return jsonify({
            "total": len(colaboradores),
            "skip": skip,
            "limit": limit,
            "dados": [modelo_para_dict(c) for c in colaboradores]
        }), 200
    
    except Exception as e:
        return jsonify({"erro 1": f"Erro ao listar colaboradores: {str(e)}"}), 500
    
    finally:
        db.close()

# ==================== READ - Por Status ====================
@colaboradores_bp.route('/status/<string:status>', methods=['GET'])
def listar_por_status(status):
    """
    Listar colaboradores por status
    ---
    tags:
      - Colaboradores
    summary: Lista colaboradores por status
    description: Retorna colaboradores com um status específico
    parameters:
      - name: status
        in: path
        type: string
        required: true
        example: ativo
        enum: [ativo, vaga, inativo, afastado]
    responses:
      200:
        description: Lista de colaboradores
      500:
        description: Erro interno do servidor
    """
    db = SessionLocal()
    try:
        colaboradores = ColaboradorService.listar_por_status(db, status)
        
        return jsonify({
            "total": len(colaboradores),
            "status": status,
            "dados": [modelo_para_dict(c) for c in colaboradores]
        }), 200
    
    except Exception as e:
        return jsonify({"erro": f"Erro ao listar colaboradores: {str(e)}"}), 500
    
    finally:
        db.close()

# ==================== READ - Por Cargo ====================
@colaboradores_bp.route('/cargo/<int:cargo_id>', methods=['GET'])
def listar_por_cargo(cargo_id):
    """
    Listar colaboradores por cargo
    ---
    tags:
      - Colaboradores
    summary: Lista colaboradores de um cargo
    description: Retorna todos os colaboradores de um cargo específico
    parameters:
      - name: cargo_id
        in: path
        type: integer
        required: true
        example: 1
    responses:
      200:
        description: Lista de colaboradores
      404:
        description: Cargo não encontrado
      500:
        description: Erro interno do servidor
    """
    db = SessionLocal()
    try:
        colaboradores = ColaboradorService.listar_por_cargo(db, cargo_id)
        
        return jsonify({
            "total": len(colaboradores),
            "cargo_id": cargo_id,
            "dados": [modelo_para_dict(c) for c in colaboradores]
        }), 200
    
    except ValueError as e:
        return jsonify({"erro": str(e)}), 404
    
    except Exception as e:
        return jsonify({"erro": f"Erro ao listar colaboradores: {str(e)}"}), 500
    
    finally:
        db.close()

# ==================== READ - Por Setor ====================
@colaboradores_bp.route('/setor/<int:setor_id>', methods=['GET'])
def listar_por_setor(setor_id):
    """
    Listar colaboradores por setor
    ---
    tags:
      - Colaboradores
    summary: Lista colaboradores de um setor
    description: Retorna todos os colaboradores de um setor específico
    parameters:
      - name: setor_id
        in: path
        type: integer
        required: true
        example: 1
    responses:
      200:
        description: Lista de colaboradores
      500:
        description: Erro interno do servidor
    """
    db = SessionLocal()
    try:
        colaboradores = ColaboradorService.listar_por_setor(db, setor_id)
        
        return jsonify({
            "total": len(colaboradores),
            "setor_id": setor_id,
            "dados": [modelo_para_dict(c) for c in colaboradores]
        }), 200
    
    except Exception as e:
        return jsonify({"erro": f"Erro ao listar colaboradores: {str(e)}"}), 500
    
    finally:
        db.close()

# ==================== READ - Por Senioridade ====================
@colaboradores_bp.route('/senioridade/<string:senioridade>', methods=['GET'])
def listar_por_senioridade(senioridade):
    """
    Listar colaboradores por senioridade
    ---
    tags:
      - Colaboradores
    summary: Lista colaboradores por senioridade
    description: Retorna colaboradores com uma senioridade específica
    parameters:
      - name: senioridade
        in: path
        type: string
        required: true
        example: sênior
        enum: [junior, intermediário, sênior, especialista]
    responses:
      200:
        description: Lista de colaboradores
      500:
        description: Erro interno do servidor
    """
    db = SessionLocal()
    try:
        colaboradores = ColaboradorService.listar_por_senioridade(db, senioridade)
        
        return jsonify({
            "total": len(colaboradores),
            "senioridade": senioridade,
            "dados": [modelo_para_dict(c) for c in colaboradores]
        }), 200
    
    except Exception as e:
        return jsonify({"erro": f"Erro ao listar colaboradores: {str(e)}"}), 500
    
    finally:
        db.close()

# ==================== READ - Ativos ====================
@colaboradores_bp.route('/ativos', methods=['GET'])
def listar_ativos():
    """
    Listar apenas colaboradores ativos
    ---
    tags:
      - Colaboradores
    summary: Lista apenas colaboradores ativos
    description: Retorna todos os colaboradores com status ativo
    responses:
      200:
        description: Lista de colaboradores ativos
      500:
        description: Erro interno do servidor
    """
    db = SessionLocal()
    try:
        colaboradores = ColaboradorService.listar_ativos(db)
        
        return jsonify({
            "total": len(colaboradores),
            "dados": [modelo_para_dict(c) for c in colaboradores]
        }), 200
    
    except Exception as e:
        return jsonify({"erro": f"Erro ao listar colaboradores: {str(e)}"}), 500
    
    finally:
        db.close()

# ==================== UPDATE ====================
@colaboradores_bp.route('/<int:colaborador_id>', methods=['PUT'])
def atualizar_colaborador(colaborador_id):
    """
    Atualizar colaborador
    ---
    tags:
      - Colaboradores
    summary: Atualiza um colaborador existente
    description: Atualiza os dados de um colaborador específico
    parameters:
      - name: colaborador_id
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
            cargo_id:
              type: integer
              example: 2
            nome_completo:
              type: string
              example: João da Silva
            documento:
              type: string
              example: 12345678901
            email:
              type: string
              example: joao@company.com
            salario_atual:
              type: number
              example: 9500.00
            status:
              type: string
              enum: [ativo, vaga, inativo, afastado]
    responses:
      200:
        description: Colaborador atualizado com sucesso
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
        
        colaborador_schema = ColaboradorUpdateSchema(**dados)
        colaborador = ColaboradorService.atualizar_colaborador(db, colaborador_id, colaborador_schema)
        
        return jsonify(modelo_para_dict(colaborador)), 200
    
    except ValidationError as e:
        return jsonify({
            "erro": "Validação falhou",
            "detalhes": e.errors()
        }), 400
    
    except ValueError as e:
        return jsonify({"erro": str(e)}), 404
    
    except Exception as e:
        return jsonify({"erro": f"Erro ao atualizar colaborador: {str(e)}"}), 500
    
    finally:
        db.close()

# ==================== DELETE ====================
@colaboradores_bp.route('/<int:colaborador_id>', methods=['DELETE'])
def deletar_colaborador(colaborador_id):
    """
    Inativar colaborador
    ---
    tags:
      - Colaboradores
    summary: Inativa um colaborador
    description: Marca um colaborador como inativo
    parameters:
      - name: colaborador_id
        in: path
        type: integer
        required: true
        example: 1
    responses:
      200:
        description: Colaborador inativado com sucesso
      404:
        description: Colaborador não encontrado
      500:
        description: Erro interno do servidor
    """
    db = SessionLocal()
    try:
        resultado = ColaboradorService.deletar_colaborador(db, colaborador_id)
        return jsonify(resultado), 200
    
    except ValueError as e:
        return jsonify({"erro": str(e)}), 404
    
    except Exception as e:
        return jsonify({"erro": f"Erro ao deletar colaborador: {str(e)}"}), 500
    
    finally:
        db.close()

# ==================== BONUS: Informações Detalhadas ====================
@colaboradores_bp.route('/<int:colaborador_id>/detalhes', methods=['GET'])
def obter_informacoes_detalhadas(colaborador_id):
    """
    Obter informações detalhadas
    ---
    tags:
      - Colaboradores
    summary: Retorna informações completas do colaborador
    description: Obtém dados completos incluindo cargo, setor e experiência
    parameters:
      - name: colaborador_id
        in: path
        type: integer
        required: true
        example: 1
    responses:
      200:
        description: Informações detalhadas
      404:
        description: Colaborador não encontrado
      500:
        description: Erro interno do servidor
    """
    db = SessionLocal()
    try:
        resultado = ColaboradorService.obter_informacoes_detalhadas(db, colaborador_id)
        return jsonify(resultado), 200
    
    except ValueError as e:
        return jsonify({"erro": str(e)}), 404
    
    except Exception as e:
        return jsonify({"erro": f"Erro ao obter informações: {str(e)}"}), 500
    
    finally:
        db.close()

# ==================== BONUS: Por Faixa Salarial ====================
@colaboradores_bp.route('/faixa-salarial/<float:salario_min>/<float:salario_max>', methods=['GET'])
def listar_por_faixa_salarial(salario_min, salario_max):
    """
    Listar colaboradores por faixa salarial
    ---
    tags:
      - Colaboradores
    summary: Lista colaboradores dentro de uma faixa salarial
    description: Retorna colaboradores com salário dentro da faixa especificada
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
        description: Lista de colaboradores na faixa salarial
      400:
        description: Faixa salarial inválida
      500:
        description: Erro interno do servidor
    """
    db = SessionLocal()
    try:
        if salario_min < 0 or salario_max < 0 or salario_min > salario_max:
            return jsonify({"erro": "Faixa salarial inválida"}), 400
        
        colaboradores = ColaboradorService.listar_por_faixa_salarial(db, salario_min, salario_max)
        
        return jsonify({
            "total": len(colaboradores),
            "faixa_salarial": {
                "minimo": salario_min,
                "maximo": salario_max
            },
            "dados": [modelo_para_dict(c) for c in colaboradores]
        }), 200
    
    except Exception as e:
        return jsonify({"erro": f"Erro ao listar colaboradores: {str(e)}"}), 500
    
    finally:
        db.close()