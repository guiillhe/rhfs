from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
import sys
from pathlib import Path

# Adicionar diretório raiz ao path
sys.path.insert(0, str(Path(__file__).parent.parent))

from models.organizacao import Cargo, Filial, Diretoria, Setor
from schemas.cargo_schema import CargoCreateSchema, CargoUpdateSchema

class CargoService:
    """Lógica de negócio para Cargos"""
    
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
    def validar_setor_existe(db: Session, setor_id: int, diretoria_id: int = None, filial_id: int = None) -> Setor:
        """Valida se setor existe, está ativo e pertence à diretoria/filial (se fornecida)"""
        query = db.query(Setor).filter(
            Setor.id == setor_id,
            Setor.ativo == True
        )
        
        if diretoria_id:
            query = query.filter(Setor.diretoria_id == diretoria_id)
        
        if filial_id:
            query = query.filter(Setor.filial_id == filial_id)
        
        setor = query.first()
        
        if not setor:
            raise ValueError(f"Setor {setor_id} não encontrado ou inativo")
        
        return setor
    
    @staticmethod
    def criar_cargo(db: Session, cargo_schema: CargoCreateSchema) -> Cargo:
        """Cria novo cargo"""
        try:
            # Validar filial
            CargoService.validar_filial_existe(db, cargo_schema.filial_id)
            
            # Validar diretoria (e que pertence à filial)
            CargoService.validar_diretoria_existe(db, cargo_schema.diretoria_id, cargo_schema.filial_id)
            
            # Validar setor (e que pertence à diretoria/filial)
            CargoService.validar_setor_existe(
                db,
                cargo_schema.setor_id,
                cargo_schema.diretoria_id,
                cargo_schema.filial_id
            )
            
            # Validar que salário máximo >= salário mínimo
            if cargo_schema.salario_maximo > 0 and cargo_schema.salario_minimo > cargo_schema.salario_maximo:
                raise ValueError("Salário mínimo não pode ser maior que salário máximo")
            
            cargo = Cargo(
                filial_id=cargo_schema.filial_id,
                diretoria_id=cargo_schema.diretoria_id,
                setor_id=cargo_schema.setor_id,
                nome=cargo_schema.nome,
                descricao=cargo_schema.descricao,
                cbo=cargo_schema.cbo,
                quantidade_prevista=cargo_schema.quantidade_prevista,
                salario_minimo=cargo_schema.salario_minimo,
                salario_maximo=cargo_schema.salario_maximo,
                ativo=True
            )
            db.add(cargo)
            db.commit()
            db.refresh(cargo)
            return cargo
        
        except ValueError as e:
            db.rollback()
            raise e
        except IntegrityError as e:
            db.rollback()
            raise ValueError("Erro de integridade ao criar cargo")
        except Exception as e:
            db.rollback()
            raise Exception(f"Erro ao criar cargo: {str(e)}")
    
    @staticmethod
    def obter_cargo(db: Session, cargo_id: int) -> Cargo:
        """Obtém cargo por ID"""
        cargo = db.query(Cargo).filter(
            Cargo.id == cargo_id,
            Cargo.ativo == True
        ).first()
        
        if not cargo:
            raise ValueError(f"Cargo {cargo_id} não encontrado")
        
        return cargo
    
    @staticmethod
    def listar_cargos(db: Session, skip: int = 0, limit: int = 100) -> list:
        """Lista todos os cargos ativos"""
        return db.query(Cargo).filter(
            Cargo.ativo == True
        ).offset(skip).limit(limit).all()
    
    @staticmethod
    def listar_por_setor(db: Session, setor_id: int) -> list:
        """Lista cargos de um setor específico"""
        # Validar setor
        CargoService.validar_setor_existe(db, setor_id)
        
        return db.query(Cargo).filter(
            Cargo.setor_id == setor_id,
            Cargo.ativo == True
        ).all()
    
    @staticmethod
    def listar_por_diretoria(db: Session, diretoria_id: int) -> list:
        """Lista cargos de uma diretoria específica"""
        # Validar diretoria
        CargoService.validar_diretoria_existe(db, diretoria_id)
        
        return db.query(Cargo).filter(
            Cargo.diretoria_id == diretoria_id,
            Cargo.ativo == True
        ).all()
    
    @staticmethod
    def listar_por_filial(db: Session, filial_id: int) -> list:
        """Lista cargos de uma filial específica"""
        # Validar filial
        CargoService.validar_filial_existe(db, filial_id)
        
        return db.query(Cargo).filter(
            Cargo.filial_id == filial_id,
            Cargo.ativo == True
        ).all()
    
    @staticmethod
    def listar_por_cbo(db: Session, cbo: str) -> list:
        """Lista cargos por código CBO"""
        return db.query(Cargo).filter(
            Cargo.cbo == cbo,
            Cargo.ativo == True
        ).all()
    
    @staticmethod
    def atualizar_cargo(db: Session, cargo_id: int, cargo_schema: CargoUpdateSchema) -> Cargo:
        """Atualiza cargo existente"""
        try:
            cargo = CargoService.obter_cargo(db, cargo_id)
            
            # Se alterar filial, validar nova filial
            if cargo_schema.filial_id and cargo_schema.filial_id != cargo.filial_id:
                CargoService.validar_filial_existe(db, cargo_schema.filial_id)
            
            # Se alterar diretoria, validar nova diretoria
            if cargo_schema.diretoria_id and cargo_schema.diretoria_id != cargo.diretoria_id:
                nova_filial = cargo_schema.filial_id or cargo.filial_id
                CargoService.validar_diretoria_existe(db, cargo_schema.diretoria_id, nova_filial)
            
            # Se alterar setor, validar novo setor
            if cargo_schema.setor_id and cargo_schema.setor_id != cargo.setor_id:
                nova_diretoria = cargo_schema.diretoria_id or cargo.diretoria_id
                nova_filial = cargo_schema.filial_id or cargo.filial_id
                CargoService.validar_setor_existe(db, cargo_schema.setor_id, nova_diretoria, nova_filial)
            
            # Validar salários
            sal_min = cargo_schema.salario_minimo if cargo_schema.salario_minimo is not None else cargo.salario_minimo
            sal_max = cargo_schema.salario_maximo if cargo_schema.salario_maximo is not None else cargo.salario_maximo
            
            if sal_max > 0 and sal_min > sal_max:
                raise ValueError("Salário mínimo não pode ser maior que salário máximo")
            
            for campo, valor in cargo_schema.model_dump(exclude_unset=True).items():
                setattr(cargo, campo, valor)
            
            cargo.data_atualizacao = datetime.utcnow()
            db.commit()
            db.refresh(cargo)
            return cargo
        
        except ValueError as e:
            db.rollback()
            raise e
        except Exception as e:
            db.rollback()
            raise Exception(f"Erro ao atualizar cargo: {str(e)}")
    
    @staticmethod
    def deletar_cargo(db: Session, cargo_id: int) -> dict:
        """Soft delete de cargo"""
        try:
            cargo = CargoService.obter_cargo(db, cargo_id)
            cargo.ativo = False
            db.commit()
            return {"mensagem": f"Cargo {cargo_id} deletado com sucesso"}
        except Exception as e:
            db.rollback()
            raise Exception(f"Erro ao deletar cargo: {str(e)}")
    
    @staticmethod
    def obter_faixa_salarial(db: Session, cargo_id: int) -> dict:
        """Retorna a faixa salarial de um cargo"""
        cargo = CargoService.obter_cargo(db, cargo_id)
        
        return {
            "cargo_id": cargo.id,
            "cargo_nome": cargo.nome,
            "salario_minimo": cargo.salario_minimo,
            "salario_maximo": cargo.salario_maximo,
            "diferenca": cargo.salario_maximo - cargo.salario_minimo
        }
    
    @staticmethod
    def listar_cargos_por_faixa_salarial(db: Session, salario_min: float, salario_max: float) -> list:
        """Lista cargos dentro de uma faixa salarial"""
        return db.query(Cargo).filter(
            Cargo.salario_minimo >= salario_min,
            Cargo.salario_maximo <= salario_max,
            Cargo.ativo == True
        ).all()
    
    @staticmethod
    def obter_vagas_disponiveis(db: Session, cargo_id: int) -> dict:
        """Retorna informações sobre vagas disponíveis"""
        from models.colaborador import Colaborador
        
        cargo = CargoService.obter_cargo(db, cargo_id)
        
        # Contar colaboradores neste cargo (ativos)
        colaboradores_ativos = db.query(Colaborador).filter(
            Colaborador.cargo_id == cargo_id,
            Colaborador.status == "ativo"
        ).count()
        
        vagas_disponiveis = cargo.quantidade_prevista - colaboradores_ativos
        
        return {
            "cargo_id": cargo.id,
            "cargo_nome": cargo.nome,
            "quantidade_prevista": cargo.quantidade_prevista,
            "colaboradores_ativos": colaboradores_ativos,
            "vagas_disponiveis": max(0, vagas_disponiveis),
            "cargo_cheio": colaboradores_ativos >= cargo.quantidade_prevista
        }