from datetime import datetime, date
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
import sys
from pathlib import Path

# Adicionar diretório raiz ao path
sys.path.insert(0, str(Path(__file__).parent.parent))

from models.colaborador import Colaborador
from models.organizacao import Cargo
from schemas.colaborador_schema import ColaboradorCreateSchema, ColaboradorUpdateSchema

class ColaboradorService:
    """Lógica de negócio para Colaboradores"""
    
    @staticmethod
    def validar_cargo_existe(db: Session, cargo_id: int) -> Cargo:
        """Valida se cargo existe e está ativo"""
        cargo = db.query(Cargo).filter(
            Cargo.id == cargo_id,
            Cargo.ativo == True
        ).first()
        
        if not cargo:
            raise ValueError(f"Cargo {cargo_id} não encontrado ou inativo")
        
        return cargo
    
    @staticmethod
    def validar_documento_unico(db: Session, documento: str, colaborador_id: int = None) -> bool:
        """Valida se documento é único"""
        query = db.query(Colaborador).filter(Colaborador.documento == documento)
        
        if colaborador_id:
            query = query.filter(Colaborador.id != colaborador_id)
        
        existe = query.first()
        
        if existe:
            raise ValueError(f"Documento {documento} já está em uso")
        
        return True
    
    @staticmethod
    def validar_email_unico(db: Session, email: str, colaborador_id: int = None) -> bool:
        """Valida se email é único"""
        query = db.query(Colaborador).filter(Colaborador.email == email)
        
        if colaborador_id:
            query = query.filter(Colaborador.id != colaborador_id)
        
        existe = query.first()
        
        if existe:
            raise ValueError(f"Email {email} já está em uso")
        
        return True
    
    @staticmethod
    def calcular_senioridade(anos_empresa: float) -> str:
        """Calcula senioridade baseado em anos na empresa"""
        if anos_empresa < 1:
            return "junior"
        elif anos_empresa < 5:
            return "intermediário"
        elif anos_empresa < 10:
            return "sênior"
        else:
            return "especialista"
    
    @staticmethod
    def calcular_anos_empresa(admissao: date) -> float:
        """Calcula anos na empresa"""
        if not admissao:
            return 0.0
        
        hoje = datetime.now().date()        
        diferenca = hoje - date(admissao.year, admissao.month, admissao.day) 
            
        return round(diferenca.days / 365.25, 2)
    
    @staticmethod
    def criar_colaborador(db: Session, colaborador_schema: ColaboradorCreateSchema) -> Colaborador:
        """Cria novo colaborador"""
        try:
            # Validar cargo
            cargo = ColaboradorService.validar_cargo_existe(db, colaborador_schema.cargo_id)
            
            # Validar documento único
            ColaboradorService.validar_documento_unico(db, colaborador_schema.documento)
            
            # Validar email único
            ColaboradorService.validar_email_unico(db, colaborador_schema.email)
            
            # Validar que data de admissão não é no futuro
            if colaborador_schema.admissao > datetime.now().date():
                raise ValueError("Data de admissão não pode ser no futuro")
            
            # Calcular anos empresa e senioridade
            anos_empresa = ColaboradorService.calcular_anos_empresa(colaborador_schema.admissao)
            senioridade = ColaboradorService.calcular_senioridade(anos_empresa)
            
            colaborador = Colaborador(
                cargo_id=colaborador_schema.cargo_id,
                nome_completo=colaborador_schema.nome_completo,
                documento=colaborador_schema.documento,
                data_nascimento=colaborador_schema.data_nascimento,
                email=colaborador_schema.email,
                telefone=colaborador_schema.telefone,
                endereco=colaborador_schema.endereco,
                cidade=colaborador_schema.cidade,
                estado=colaborador_schema.estado,
                admissao=colaborador_schema.admissao,
                salario_atual=colaborador_schema.salario_atual,
                status=colaborador_schema.status,
                anos_empresa=anos_empresa,
                senioridade=senioridade
            )
            db.add(colaborador)
            db.commit()
            db.refresh(colaborador)
            return colaborador
        
        except ValueError as e:
            db.rollback()
            raise e
        except IntegrityError as e:
            db.rollback()
            raise ValueError("Erro de integridade ao criar colaborador")
        except Exception as e:
            db.rollback()
            raise Exception(f"Erro ao criar colaborador: {str(e)}")
    
    @staticmethod
    def obter_colaborador(db: Session, colaborador_id: int) -> Colaborador:
        """Obtém colaborador por ID"""
        colaborador = db.query(Colaborador).filter(
            Colaborador.id == colaborador_id
        ).first()
        
        if not colaborador:
            raise ValueError(f"Colaborador {colaborador_id} não encontrado")
        
        # Atualizar anos_empresa e senioridade
        colaborador.anos_empresa = ColaboradorService.calcular_anos_empresa(colaborador.admissao)
        colaborador.senioridade = ColaboradorService.calcular_senioridade(colaborador.anos_empresa)
        
        return colaborador
    
    @staticmethod
    def listar_colaboradores(db: Session, skip: int = 0, limit: int = 100) -> list:
        """Lista todos os colaboradores"""
        colaboradores = db.query(Colaborador).offset(skip).limit(limit).all()
       
        # Atualizar cálculos dinâmicos
        for col in colaboradores:
            col.anos_empresa = ColaboradorService.calcular_anos_empresa(col.admissao)
            col.senioridade = ColaboradorService.calcular_senioridade(col.anos_empresa)
        
        return colaboradores
    
    @staticmethod
    def listar_por_status(db: Session, status: str) -> list:
        """Lista colaboradores por status"""
        return db.query(Colaborador).filter(
            Colaborador.status == status
        ).all()
    
    @staticmethod
    def listar_por_cargo(db: Session, cargo_id: int) -> list:
        """Lista colaboradores de um cargo"""
        # Validar cargo
        ColaboradorService.validar_cargo_existe(db, cargo_id)
        
        return db.query(Colaborador).filter(
            Colaborador.cargo_id == cargo_id
        ).all()
    
    @staticmethod
    def listar_por_setor(db: Session, setor_id: int) -> list:
        """Lista colaboradores de um setor"""
        return db.query(Colaborador).join(Cargo).filter(
            Cargo.setor_id == setor_id
        ).all()
    
    @staticmethod
    def listar_por_senioridade(db: Session, senioridade: str) -> list:
        """Lista colaboradores por senioridade"""
        colaboradores = db.query(Colaborador).all()
        
        resultado = []
        for col in colaboradores:
            col.anos_empresa = ColaboradorService.calcular_anos_empresa(col.admissao)
            col_senioridade = ColaboradorService.calcular_senioridade(col.anos_empresa)
            
            if col_senioridade == senioridade:
                col.senioridade = col_senioridade
                resultado.append(col)
        
        return resultado
    
    @staticmethod
    def listar_ativos(db: Session) -> list:
        """Lista apenas colaboradores ativos"""
        return db.query(Colaborador).filter(
            Colaborador.status == "ativo"
        ).all()
    
    @staticmethod
    def atualizar_colaborador(db: Session, colaborador_id: int, colaborador_schema: ColaboradorUpdateSchema) -> Colaborador:
        """Atualiza colaborador existente"""
        try:
            colaborador = ColaboradorService.obter_colaborador(db, colaborador_id)
            
            # Se alterar cargo, validar novo cargo
            if colaborador_schema.cargo_id and colaborador_schema.cargo_id != colaborador.cargo_id:
                ColaboradorService.validar_cargo_existe(db, colaborador_schema.cargo_id)
            
            # Se alterar documento, validar unicidade
            if colaborador_schema.documento and colaborador_schema.documento != colaborador.documento:
                ColaboradorService.validar_documento_unico(db, colaborador_schema.documento, colaborador_id)
            
            # Se alterar email, validar unicidade
            if colaborador_schema.email and colaborador_schema.email != colaborador.email:
                ColaboradorService.validar_email_unico(db, colaborador_schema.email, colaborador_id)
            
            # Se alterar data de admissão, validar que não é no futuro
            if colaborador_schema.admissao and colaborador_schema.admissao > datetime.now().date():
                raise ValueError("Data de admissão não pode ser no futuro")
            
            for campo, valor in colaborador_schema.model_dump(exclude_unset=True).items():
                setattr(colaborador, campo, valor)
            
            # Recalcular anos_empresa e senioridade
            colaborador.anos_empresa = ColaboradorService.calcular_anos_empresa(colaborador.admissao)
            colaborador.senioridade = ColaboradorService.calcular_senioridade(colaborador.anos_empresa)
            
            colaborador.data_atualizacao = datetime.utcnow()
            db.commit()
            db.refresh(colaborador)
            return colaborador
        
        except ValueError as e:
            db.rollback()
            raise e
        except Exception as e:
            db.rollback()
            raise Exception(f"Erro ao atualizar colaborador: {str(e)}")
    
    @staticmethod
    def deletar_colaborador(db: Session, colaborador_id: int) -> dict:
        """Soft delete de colaborador (marca como inativo)"""
        try:
            colaborador = ColaboradorService.obter_colaborador(db, colaborador_id)
            
            if colaborador.status == "inativo":
                raise ValueError("Colaborador já está inativo")
            
            colaborador.status = "inativo"
            db.commit()
            return {"mensagem": f"Colaborador {colaborador_id} inativado com sucesso"}
        except Exception as e:
            db.rollback()
            raise Exception(f"Erro ao deletar colaborador: {str(e)}")
    
    @staticmethod
    def obter_informacoes_detalhadas(db: Session, colaborador_id: int) -> dict:
        """Obtém informações detalhadas do colaborador"""
        colaborador = ColaboradorService.obter_colaborador(db, colaborador_id)
        
        return {
            "id": colaborador.id,
            "nome_completo": colaborador.nome_completo,
            "documento": colaborador.documento,
            "email": colaborador.email,
            "telefone": colaborador.telefone,
            "cargo": {
                "id": colaborador.cargo.id,
                "nome": colaborador.cargo.nome,
                "setor": {
                    "id": colaborador.cargo.setor.id,
                    "nome": colaborador.cargo.setor.nome,
                    "diretoria": {
                        "id": colaborador.cargo.setor.diretoria.id,
                        "nome": colaborador.cargo.setor.diretoria.nome
                    }
                }
            },
            "experiencia": {
                "admissao": colaborador.admissao.isoformat(),
                "anos_empresa": colaborador.anos_empresa,
                "senioridade": colaborador.senioridade
            },
            "salario": {
                "atual": colaborador.salario_atual,
                "faixa_cargo_minimo": colaborador.cargo.salario_minimo,
                "faixa_cargo_maximo": colaborador.cargo.salario_maximo
            },
            "status": colaborador.status,
            "localizacao": {
                "endereco": colaborador.endereco,
                "cidade": colaborador.cidade,
                "estado": colaborador.estado
            },
            "datas": {
                "nascimento": colaborador.data_nascimento.isoformat() if colaborador.data_nascimento else None,
                "criacao": colaborador.data_criacao.isoformat() if colaborador.data_criacao else None,
                "atualizacao": colaborador.data_atualizacao.isoformat() if colaborador.data_atualizacao else None
            }
        }
    
    @staticmethod
    def listar_por_faixa_salarial(db: Session, salario_min: float, salario_max: float) -> list:
        """Lista colaboradores dentro de uma faixa salarial"""
        return db.query(Colaborador).filter(
            Colaborador.salario_atual >= salario_min,
            Colaborador.salario_atual <= salario_max
        ).all()