from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, ForeignKey, Enum, DateTime, Boolean, Date, Index
from sqlalchemy.orm import relationship
from models.base import BaseModel
from .organizacao import EstadoEnum
import enum

class StatusColaboradorEnum(str, enum.Enum):
    """State Machine para status do colaborador"""
    ativo = "ativo"
    afastado = "afastado"
    desligado = "desligado"
    inativo = "inativo"
    repor = "repor"

class SenioridadeEnum(str, enum.Enum):
    """Níveis de senioridade"""
    junior = "junior"
    pleno = "pleno"
    senior = "senior"
    especialista = "especialista"
    lideranca = "lideranca"

class Colaborador(BaseModel):
    """Colaboradores da empresa"""
    
    __tablename__ = 'colaboradores'
    
    # Identificação
    documento = Column(String(20), unique=True, nullable=False, index=True)
    nome = Column(String(255), nullable=False, index=True)
    data_nascimento = Column(Date, nullable=True)
    sobrenome = Column(String(255), nullable=False)
    email = Column(String(255), unique=True, nullable=True, index=True)
    telefone = Column(String(15), nullable=True)

    #endereco
    endereco = Column(String(500), nullable=True)
    cidade = Column(String(100), nullable=True)
    estado = Column(Enum(EstadoEnum), nullable=False, index=True)
    
    # Estrutura Organizacional
    filial_id = Column(Integer, ForeignKey('filiais.id', ondelete='SET NULL'), nullable=True)
    diretoria_id = Column(Integer, ForeignKey('diretorias.id', ondelete='SET NULL'), nullable=True, index=True)
    setor_id = Column(Integer, ForeignKey('setores.id', ondelete='SET NULL'), nullable=True, index=True)
    cargo_id = Column(Integer, ForeignKey('cargos.id', ondelete='SET NULL'), nullable=True, index=True)
    
    # Dados Funcionais
    documento_admissao = Column(Date, nullable=True)
    admissao = Column(DateTime, nullable=False, default=datetime.utcnow, index=True)
    data_desligamento = Column(DateTime, nullable=True)
    salario_atual = Column(Float, default=0.0, nullable=False)
    
    # Status (State Machine - apenas um por vez)
    status = Column(Enum(StatusColaboradorEnum), default=StatusColaboradorEnum.ativo, nullable=False, index=True)
    senioridade = Column(Enum(SenioridadeEnum), default=SenioridadeEnum.junior, nullable=False)
    
    # Flags de Rastreabilidade
    afastado = Column(Boolean, default=False, nullable=False)
    desligado = Column(Boolean, default=False, nullable=False)
    repor = Column(Boolean, default=False, nullable=False)
    inativo = Column(Boolean, default=False, nullable=False)
    
    # Relationships
    filial = relationship("Filial")
    diretoria = relationship("Diretoria", foreign_keys=[diretoria_id])
    setor = relationship("Setor", foreign_keys=[setor_id])
    cargo = relationship("Cargo", back_populates="colaboradores", foreign_keys=[cargo_id])
    diretorias_lideradas = relationship("Diretoria", foreign_keys="Diretoria.diretor_id", back_populates="diretor")
    historico_salarios = relationship("HistoricoSalario", back_populates="colaborador", cascade="all, delete-orphan")
    historico_cargos = relationship("HistoricoCargo", back_populates="colaborador", cascade="all, delete-orphan")
    carreiras = relationship("Carreira", back_populates="colaborador", cascade="all, delete-orphan")
    
    __table_args__ = (
        Index('ix_colaborador_documento', 'documento'),
        Index('ix_colaborador_diretoria_id', 'diretoria_id'),
        Index('ix_colaborador_setor_id', 'setor_id'),
        Index('ix_colaborador_cargo_id', 'cargo_id'),
        Index('ix_colaborador_status', 'status'),
        Index('ix_colaborador_admissao', 'admissao'),
    )
    
    def calcular_anos_empresa(self):
        """Calcula anos desde admissão"""
        return (datetime.utcnow() - self.admissao).days / 365.25
    
    def calcular_anos_cargo(self):
        """Calcula anos no cargo atual"""
        if self.historico_cargos:
            cargo_atual = next((h for h in self.historico_cargos if h.data_saida is None), None)
            if cargo_atual:
                print('passou',(datetime.utcnow() - cargo_atual.data_inicio).days / 365.25)
                return (datetime.utcnow() - cargo_atual.data_inicio).days / 365.25
        return 0.0
    
    @property
    def nome_completo(self):
        """Propriedade para nome completo"""
        return f"{self.nome} {self.sobrenome}"
    
    def __repr__(self):
        return f"<Colaborador(id={self.id}, documento='{self.documento}', nome='{self.nome_completo}', status='{self.status.value}')>"

class HistoricoSalario(BaseModel):
    """Auditoria de salários"""
    
    __tablename__ = 'historico_salarios'
    
    colaborador_id = Column(Integer, ForeignKey('colaboradores.id', ondelete='CASCADE'), nullable=False, index=True)
    salario_anterior = Column(Float, nullable=False)
    salario_novo = Column(Float, nullable=False)
    motivo = Column(String(500), nullable=True)
    data_vigencia = Column(DateTime, nullable=False, default=datetime.utcnow)
    usuario_alteracao = Column(String(255), nullable=True)
    
    # Relationships
    colaborador = relationship("Colaborador", back_populates="historico_salarios")
    
    __table_args__ = (
        Index('ix_historico_salario_colaborador_id', 'colaborador_id'),
    )
    
    def __repr__(self):
        return f"<HistoricoSalario(id={self.id}, colaborador_id={self.colaborador_id}, salario_novo={self.salario_novo})>"

class HistoricoCargo(BaseModel):
    """Auditoria de movimentações de cargo"""
    
    __tablename__ = 'historico_cargos'
    
    colaborador_id = Column(Integer, ForeignKey('colaboradores.id', ondelete='CASCADE'), nullable=False, index=True)
    cargo_anterior_id = Column(Integer, ForeignKey('cargos.id', ondelete='SET NULL'), nullable=True)
    cargo_novo_id = Column(Integer, ForeignKey('cargos.id', ondelete='CASCADE'), nullable=False)
    data_inicio = Column(DateTime, nullable=False, default=datetime.utcnow)
    data_saida = Column(DateTime, nullable=True)
    motivo = Column(String(500), nullable=True)
    usuario_alteracao = Column(String(255), nullable=True)
    
    # Relationships
    colaborador = relationship("Colaborador", back_populates="historico_cargos")
    cargo_anterior = relationship("Cargo", foreign_keys=[cargo_anterior_id])
    cargo_novo = relationship("Cargo", foreign_keys=[cargo_novo_id])
    
    __table_args__ = (
        Index('ix_historico_cargo_colaborador_id', 'colaborador_id'),
        Index('ix_historico_cargo_data_inicio', 'data_inicio'),
    )
    
    def __repr__(self):
        return f"<HistoricoCargo(id={self.id}, colaborador_id={self.colaborador_id}, data_inicio={self.data_inicio})>"