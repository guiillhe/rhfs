from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from models import Filial
from schemas.filial_schema import FilialCreateSchema, FilialUpdateSchema

class FilialService:
    """Lógica de negócio para Filiais"""
    
    @staticmethod
    def criar_filial(db: Session, filial_schema: FilialCreateSchema) -> Filial:
        """Cria nova filial"""
        try:
            filial = Filial(
                nome=filial_schema.nome,
                cidade=filial_schema.cidade,
                estado=filial_schema.estado,
                cep=filial_schema.cep,
                endereco=filial_schema.endereco,
                telefone=filial_schema.telefone,
                email=filial_schema.email,
                ativo=True
            )
            db.add(filial)
            db.commit()
            db.refresh(filial)
            return filial
        except IntegrityError as e:
            db.rollback()
            raise ValueError(f"Erro de integridade: {str(e)}")
        except Exception as e:
            db.rollback()
            raise Exception(f"Erro ao criar filial: {str(e)}")
    
    @staticmethod
    def obter_filial(db: Session, filial_id: int) -> Filial:
        """Obtém filial por ID"""
        filial = db.query(Filial).filter(
            Filial.id == filial_id,
            Filial.ativo == True
        ).first()
        
        if not filial:
            raise ValueError(f"Filial {filial_id} não encontrada")
        
        return filial
    
    @staticmethod
    def listar_filiais(db: Session, skip: int = 0, limit: int = 100) -> list:
        """Lista todas as filiais ativas"""
        return db.query(Filial).filter(
            Filial.ativo == True
        ).offset(skip).limit(limit).all()
    
    @staticmethod
    def atualizar_filial(db: Session, filial_id: int, filial_schema: FilialUpdateSchema) -> Filial:
        """Atualiza filial existente"""
        try:
            filial = FilialService.obter_filial(db, filial_id)
            
            # Atualizar apenas campos fornecidos
            for campo, valor in filial_schema.model_dump(exclude_unset=True).items():
                setattr(filial, campo, valor)
            
            filial.data_atualizacao = datetime.utcnow()
            db.commit()
            db.refresh(filial)
            return filial
        except Exception as e:
            db.rollback()
            raise Exception(f"Erro ao atualizar filial: {str(e)}")
    
    @staticmethod
    def deletar_filial(db: Session, filial_id: int) -> dict:
        """Soft delete de filial"""
        try:
            filial = FilialService.obter_filial(db, filial_id)
            filial.ativo = False
            db.commit()
            return {"mensagem": f"Filial {filial_id} deletada com sucesso"}
        except Exception as e:
            db.rollback()
            raise Exception(f"Erro ao deletar filial: {str(e)}")
    
    @staticmethod
    def listar_por_estado(db: Session, estado: str) -> list:
        """Lista filiais por estado"""
        return db.query(Filial).filter(
            Filial.estado == estado,
            Filial.ativo == True
        ).all()