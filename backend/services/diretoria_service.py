from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
import sys
from pathlib import Path

# Adicionar diretório raiz ao path
sys.path.insert(0, str(Path(__file__).parent.parent))

from models.organizacao import Diretoria, Filial
from models.colaborador import Colaborador
from schemas.diretoria_schema import DiretoriaCreateSchema, DiretoriaUpdateSchema

class DiretoriaService:
    """Lógica de negócio para Diretorias"""
    
    @staticmethod
    def validar_filial_existe(db: Session, filial_id: int) -> Filial:
        """Valida se filial existe e está ativa"""
        filial = db.query(Filial).filter(
            Filial.id == filial_id,
            Filial.ativo == True
        ).first()
        
        if not filial:
            raise ValueError(f"Filial {filial_id} não encontrada ou inativa")
        
        return filial
    
    @staticmethod
    def validar_diretor_existe(db: Session, diretor_id: int) -> Colaborador:
        """Valida se colaborador (diretor) existe e está ativo"""
        if not diretor_id:
            return None
        
        diretor = db.query(Colaborador).filter(
            Colaborador.id == diretor_id,
            Colaborador.status == "ativo"
        ).first()
        
        if not diretor:
            raise ValueError(f"Colaborador {diretor_id} não encontrado ou inativo")
        
        return diretor
    
    @staticmethod
    def criar_diretoria(db: Session, diretoria_schema: DiretoriaCreateSchema) -> Diretoria:
        """Cria nova diretoria"""
        try:
            # Validar filial
            DiretoriaService.validar_filial_existe(db, diretoria_schema.filial_id)
            
            # Validar diretor (se fornecido)
            if diretoria_schema.diretor_id:
                DiretoriaService.validar_diretor_existe(db, diretoria_schema.diretor_id)
            
            diretoria = Diretoria(
                filial_id=diretoria_schema.filial_id,
                nome=diretoria_schema.nome,
                descricao=diretoria_schema.descricao,
                diretor_id=diretoria_schema.diretor_id,
                ativo=True
            )
            db.add(diretoria)
            db.commit()
            db.refresh(diretoria)
            return diretoria
        
        except ValueError as e:
            db.rollback()
            raise e
        except IntegrityError as e:
            db.rollback()
            raise ValueError("Erro de integridade ao criar diretoria")
        except Exception as e:
            db.rollback()
            raise Exception(f"Erro ao criar diretoria: {str(e)}")
    
    @staticmethod
    def obter_diretoria(db: Session, diretoria_id: int) -> Diretoria:
        """Obtém diretoria por ID"""
        diretoria = db.query(Diretoria).filter(
            Diretoria.id == diretoria_id,
            Diretoria.ativo == True
        ).first()
        
        if not diretoria:
            raise ValueError(f"Diretoria {diretoria_id} não encontrada")
        
        return diretoria
    
    @staticmethod
    def listar_diretorias(db: Session, skip: int = 0, limit: int = 100) -> list:
        """Lista todas as diretorias ativas"""
        return db.query(Diretoria).filter(
            Diretoria.ativo == True
        ).offset(skip).limit(limit).all()
    
    @staticmethod
    def listar_por_filial(db: Session, filial_id: int) -> list:
        """Lista diretorias de uma filial específica"""
        # Validar filial
        DiretoriaService.validar_filial_existe(db, filial_id)
        
        return db.query(Diretoria).filter(
            Diretoria.filial_id == filial_id,
            Diretoria.ativo == True
        ).all()
    
    @staticmethod
    def atualizar_diretoria(db: Session, diretoria_id: int, diretoria_schema: DiretoriaUpdateSchema) -> Diretoria:
        """Atualiza diretoria existente"""
        try:
            diretoria = DiretoriaService.obter_diretoria(db, diretoria_id)
            
            # Se alterar filial, validar nova filial
            if diretoria_schema.filial_id and diretoria_schema.filial_id != diretoria.filial_id:
                DiretoriaService.validar_filial_existe(db, diretoria_schema.filial_id)
            
            # Se alterar diretor, validar novo diretor
            if diretoria_schema.diretor_id and diretoria_schema.diretor_id != diretoria.diretor_id:
                DiretoriaService.validar_diretor_existe(db, diretoria_schema.diretor_id)
            
            # Se remover diretor (diretor_id = None)
            if diretoria_schema.diretor_id is None and hasattr(diretoria_schema, 'diretor_id'):
                # Apenas se foi explicitamente setado como None
                pass
            
            for campo, valor in diretoria_schema.model_dump(exclude_unset=True).items():
                setattr(diretoria, campo, valor)
            
            diretoria.data_atualizacao = datetime.utcnow()
            db.commit()
            db.refresh(diretoria)
            return diretoria
        
        except ValueError as e:
            db.rollback()
            raise e
        except Exception as e:
            db.rollback()
            raise Exception(f"Erro ao atualizar diretoria: {str(e)}")
    
    @staticmethod
    def deletar_diretoria(db: Session, diretoria_id: int) -> dict:
        """Soft delete de diretoria"""
        try:
            diretoria = DiretoriaService.obter_diretoria(db, diretoria_id)
            diretoria.ativo = False
            db.commit()
            return {"mensagem": f"Diretoria {diretoria_id} deletada com sucesso"}
        except Exception as e:
            db.rollback()
            raise Exception(f"Erro ao deletar diretoria: {str(e)}")
    
    @staticmethod
    def obter_diretor(db: Session, diretoria_id: int) -> dict:
        """Obtém informações do diretor de uma diretoria"""
        diretoria = DiretoriaService.obter_diretoria(db, diretoria_id)
        
        if not diretoria.diretor:
            return {"mensagem": "Diretoria sem diretor designado"}
        
        return {
            "id": diretoria.diretor.id,
            "nome": diretoria.diretor.nome_completo,
            "documento": diretoria.diretor.documento,
            "email": diretoria.diretor.email,
            "status": diretoria.diretor.status.value
        }
    
    @staticmethod
    def designar_diretor(db: Session, diretoria_id: int, diretor_id: int) -> Diretoria:
        """Designa um diretor para uma diretoria"""
        try:
            diretoria = DiretoriaService.obter_diretoria(db, diretoria_id)
            diretor = DiretoriaService.validar_diretor_existe(db, diretor_id)
            
            diretoria.diretor_id = diretor_id
            diretoria.data_atualizacao = datetime.utcnow()
            db.commit()
            db.refresh(diretoria)
            
            return diretoria
        except Exception as e:
            db.rollback()
            raise Exception(f"Erro ao designar diretor: {str(e)}")
    
    @staticmethod
    def remover_diretor(db: Session, diretoria_id: int) -> Diretoria:
        """Remove o diretor de uma diretoria"""
        try:
            diretoria = DiretoriaService.obter_diretoria(db, diretoria_id)
            
            if not diretoria.diretor_id:
                raise ValueError("Diretoria não possui diretor designado")
            
            diretoria.diretor_id = None
            diretoria.data_atualizacao = datetime.utcnow()
            db.commit()
            db.refresh(diretoria)
            
            return diretoria
        except Exception as e:
            db.rollback()
            raise Exception(f"Erro ao remover diretor: {str(e)}")