from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
import sys
from pathlib import Path

# Adicionar diretório raiz ao path
sys.path.insert(0, str(Path(__file__).parent.parent))

from models.organizacao import Setor, Filial, Diretoria
from models.colaborador import Colaborador
from schemas.setor_schema import SetorCreateSchema, SetorUpdateSchema

class SetorService:
    """Lógica de negócio para Setores"""
    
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
    def validar_diretoria_existe(db: Session, diretoria_id: int, filial_id: int = None) -> Diretoria:
        """Valida se diretoria existe, está ativa e pertence à filial (se fornecida)"""
        query = db.query(Diretoria).filter(
            Diretoria.id == diretoria_id,
            Diretoria.ativo == True
        )
        
        if filial_id:
            query = query.filter(Diretoria.filial_id == filial_id)
        
        diretoria = query.first()
        
        if not diretoria:
            if filial_id:
                raise ValueError(f"Diretoria {diretoria_id} não encontrada na filial {filial_id}")
            else:
                raise ValueError(f"Diretoria {diretoria_id} não encontrada ou inativa")
        
        return diretoria
    
    @staticmethod
    def validar_gerente_existe(db: Session, gerente_id: int) -> Colaborador:
        """Valida se colaborador (gerente) existe e está ativo"""
        if not gerente_id:
            return None
        
        gerente = db.query(Colaborador).filter(
            Colaborador.id == gerente_id,
            Colaborador.status == "ativo"
        ).first()
        
        if not gerente:
            raise ValueError(f"Colaborador {gerente_id} não encontrado ou inativo")
        
        return gerente
    
    @staticmethod
    def criar_setor(db: Session, setor_schema: SetorCreateSchema) -> Setor:
        """Cria novo setor"""
        try:
            # Validar filial
            SetorService.validar_filial_existe(db, setor_schema.filial_id)
            
            # Validar diretoria (e que pertence à filial)
            SetorService.validar_diretoria_existe(db, setor_schema.diretoria_id, setor_schema.filial_id)
            
            # Validar gerente (se fornecido)
            if setor_schema.gerente_id:
                SetorService.validar_gerente_existe(db, setor_schema.gerente_id)
            
            setor = Setor(
                filial_id=setor_schema.filial_id,
                diretoria_id=setor_schema.diretoria_id,
                nome=setor_schema.nome,
                descricao=setor_schema.descricao,
                gerente_id=setor_schema.gerente_id,
                ativo=True
            )
            db.add(setor)
            db.commit()
            db.refresh(setor)
            return setor
        
        except ValueError as e:
            db.rollback()
            raise e
        except IntegrityError as e:
            db.rollback()
            raise ValueError("Erro de integridade ao criar setor")
        except Exception as e:
            db.rollback()
            raise Exception(f"Erro ao criar setor: {str(e)}")
    
    @staticmethod
    def obter_setor(db: Session, setor_id: int) -> Setor:
        """Obtém setor por ID"""
        setor = db.query(Setor).filter(
            Setor.id == setor_id,
            Setor.ativo == True
        ).first()
        
        if not setor:
            raise ValueError(f"Setor {setor_id} não encontrado")
        
        return setor
    
    @staticmethod
    def listar_setores(db: Session, skip: int = 0, limit: int = 100) -> list:
        """Lista todos os setores ativos"""
        return db.query(Setor).filter(
            Setor.ativo == True
        ).offset(skip).limit(limit).all()
    
    @staticmethod
    def listar_por_diretoria(db: Session, diretoria_id: int) -> list:
        """Lista setores de uma diretoria específica"""
        # Validar diretoria
        SetorService.validar_diretoria_existe(db, diretoria_id)
        
        return db.query(Setor).filter(
            Setor.diretoria_id == diretoria_id,
            Setor.ativo == True
        ).all()
    
    @staticmethod
    def listar_por_filial(db: Session, filial_id: int) -> list:
        """Lista setores de uma filial específica"""
        # Validar filial
        SetorService.validar_filial_existe(db, filial_id)
        
        return db.query(Setor).filter(
            Setor.filial_id == filial_id,
            Setor.ativo == True
        ).all()
    
    @staticmethod
    def atualizar_setor(db: Session, setor_id: int, setor_schema: SetorUpdateSchema) -> Setor:
        """Atualiza setor existente"""
        try:
            setor = SetorService.obter_setor(db, setor_id)
            
            # Se alterar filial, validar nova filial
            if setor_schema.filial_id and setor_schema.filial_id != setor.filial_id:
                SetorService.validar_filial_existe(db, setor_schema.filial_id)
            
            # Se alterar diretoria, validar nova diretoria
            if setor_schema.diretoria_id and setor_schema.diretoria_id != setor.diretoria_id:
                nova_filial = setor_schema.filial_id or setor.filial_id
                SetorService.validar_diretoria_existe(db, setor_schema.diretoria_id, nova_filial)
            
            # Se alterar gerente, validar novo gerente
            if setor_schema.gerente_id and setor_schema.gerente_id != setor.gerente_id:
                SetorService.validar_gerente_existe(db, setor_schema.gerente_id)
            
            for campo, valor in setor_schema.model_dump(exclude_unset=True).items():
                setattr(setor, campo, valor)
            
            setor.data_atualizacao = datetime.utcnow()
            db.commit()
            db.refresh(setor)
            return setor
        
        except ValueError as e:
            db.rollback()
            raise e
        except Exception as e:
            db.rollback()
            raise Exception(f"Erro ao atualizar setor: {str(e)}")
    
    @staticmethod
    def deletar_setor(db: Session, setor_id: int) -> dict:
        """Soft delete de setor"""
        try:
            setor = SetorService.obter_setor(db, setor_id)
            setor.ativo = False
            db.commit()
            return {"mensagem": f"Setor {setor_id} deletado com sucesso"}
        except Exception as e:
            db.rollback()
            raise Exception(f"Erro ao deletar setor: {str(e)}")
    
    @staticmethod
    def obter_gerente(db: Session, setor_id: int) -> dict:
        """Obtém informações do gerente de um setor"""
        setor = SetorService.obter_setor(db, setor_id)
        
        if not setor.gerente:
            return {"mensagem": "Setor sem gerente designado"}
        
        return {
            "id": setor.gerente.id,
            "nome": setor.gerente.nome_completo,
            "documento": setor.gerente.documento,
            "email": setor.gerente.email,
            "status": setor.gerente.status.value
        }
    
    @staticmethod
    def designar_gerente(db: Session, setor_id: int, gerente_id: int) -> Setor:
        """Designa um gerente para um setor"""
        try:
            setor = SetorService.obter_setor(db, setor_id)
            gerente = SetorService.validar_gerente_existe(db, gerente_id)
            
            setor.gerente_id = gerente_id
            setor.data_atualizacao = datetime.utcnow()
            db.commit()
            db.refresh(setor)
            
            return setor
        except Exception as e:
            db.rollback()
            raise Exception(f"Erro ao designar gerente: {str(e)}")
    
    @staticmethod
    def remover_gerente(db: Session, setor_id: int) -> Setor:
        """Remove o gerente de um setor"""
        try:
            setor = SetorService.obter_setor(db, setor_id)
            
            if not setor.gerente_id:
                raise ValueError("Setor não possui gerente designado")
            
            setor.gerente_id = None
            setor.data_atualizacao = datetime.utcnow()
            db.commit()
            db.refresh(setor)
            
            return setor
        except Exception as e:
            db.rollback()
            raise Exception(f"Erro ao remover gerente: {str(e)}")