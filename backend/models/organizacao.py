from datetime import datetime
from sqlalchemy import Column, Integer, String, ForeignKey, Enum, DateTime, Boolean, Index, Float
from sqlalchemy.orm import relationship
from models.base import BaseModel
import enum

class EstadoEnum(str, enum.Enum):
    """Estados brasileiros"""
    AC = "AC"
    AL = "AL"
    AP = "AP"
    AM = "AM"
    BA = "BA"
    CE = "CE"
    DF = "DF"
    ES = "ES"
    GO = "GO"
    MA = "MA"
    MT = "MT"
    MS = "MS"
    MG = "MG"
    PA = "PA"
    PB = "PB"
    PR = "PR"
    PE = "PE"
    PI = "PI"
    RJ = "RJ"
    RN = "RN"
    RS = "RS"
    RO = "RO"
    RR = "RR"
    SC = "SC"
    SP = "SP"
    SE = "SE"
    TO = "TO"

class Filial(BaseModel):
    """Filiais/Unidades da empresa"""
    
    __tablename__ = 'filiais'
    
    nome = Column(String(255), nullable=False, unique=True, index=True)
    cidade = Column(String(255), nullable=False, index=True)
    estado = Column(Enum(EstadoEnum), nullable=False, index=True)
    cep = Column(String(10), nullable=True)
    endereco = Column(String(500), nullable=True)
    telefone = Column(String(15), nullable=True)
    email = Column(String(255), nullable=True)
    
    # Relationships
    diretorias = relationship("Diretoria", back_populates="filial", cascade="all, delete-orphan")
    setores = relationship("Setor", back_populates="filial", cascade="all, delete-orphan")
    cargos = relationship("Cargo", back_populates="filial", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Filial(id={self.id}, nome='{self.nome}', estado='{self.estado.value}')>"

class Diretoria(BaseModel):
    """Diretorias da empresa"""
    
    __tablename__ = 'diretorias'
    
    filial_id = Column(Integer, ForeignKey('filiais.id', ondelete='CASCADE'), nullable=False, index=True)
    nome = Column(String(255), nullable=False, index=True)
    descricao = Column(String(1000), nullable=True)
    diretor_id = Column(Integer, ForeignKey('colaboradores.id', ondelete='SET NULL'), nullable=True, index=True)
    
    # Relationships
    filial = relationship("Filial", back_populates="diretorias")
    diretor = relationship("Colaborador", foreign_keys=[diretor_id], back_populates="diretorias_lideradas")
    setores = relationship("Setor", back_populates="diretoria", cascade="all, delete-orphan")
    cargos = relationship("Cargo", back_populates="diretoria")
    
    __table_args__ = (
        Index('ix_diretoria_filial_id', 'filial_id'),
        Index('ix_diretoria_diretor_id', 'diretor_id'),
    )
    
    def __repr__(self):
        return f"<Diretoria(id={self.id}, nome='{self.nome}', filial_id={self.filial_id})>"

class Setor(BaseModel):
    """Setores dentro das diretorias"""
    
    __tablename__ = 'setores'
    
    filial_id = Column(Integer, ForeignKey('filiais.id', ondelete='CASCADE'), nullable=False, index=True)
    diretoria_id = Column(Integer, ForeignKey('diretorias.id', ondelete='CASCADE'), nullable=False, index=True)
    nome = Column(String(255), nullable=False, index=True)
    descricao = Column(String(1000), nullable=True)
    gerente_id = Column(Integer, ForeignKey('colaboradores.id', ondelete='SET NULL'), nullable=True)
    
    # Relationships
    filial = relationship("Filial", back_populates="setores")
    diretoria = relationship("Diretoria", back_populates="setores")
    gerente = relationship("Colaborador", foreign_keys=[gerente_id])
    cargos = relationship("Cargo", back_populates="setor", cascade="all, delete-orphan")
    
    __table_args__ = (
        Index('ix_setor_diretoria_id', 'diretoria_id'),
        Index('ix_setor_filial_id', 'filial_id'),
    )
    
    def __repr__(self):
        return f"<Setor(id={self.id}, nome='{self.nome}', diretoria_id={self.diretoria_id})>"

class Cargo(BaseModel):
    """Cargos disponíveis na estrutura"""
    
    __tablename__ = 'cargos'
    
    filial_id = Column(Integer, ForeignKey('filiais.id', ondelete='CASCADE'), nullable=False, index=True)
    diretoria_id = Column(Integer, ForeignKey('diretorias.id', ondelete='CASCADE'), nullable=False, index=True)
    setor_id = Column(Integer, ForeignKey('setores.id', ondelete='CASCADE'), nullable=False, index=True)
    nome = Column(String(255), nullable=False, index=True)
    descricao = Column(String(1000), nullable=True)
    cbo = Column(String(10), nullable=True, index=True)
    quantidade_prevista = Column(Integer, default=1, nullable=False)
    salario_minimo = Column(Float, nullable=False, default=0.0)
    salario_maximo = Column(Float, nullable=False, default=0.0)
    
    # Relationships
    filial = relationship("Filial", back_populates="cargos")
    diretoria = relationship("Diretoria", back_populates="cargos")
    setor = relationship("Setor", back_populates="cargos")
    colaboradores = relationship("Colaborador", back_populates="cargo", foreign_keys="Colaborador.cargo_id")
    
    __table_args__ = (
        Index('ix_cargo_setor_id', 'setor_id'),
        Index('ix_cargo_diretoria_id', 'diretoria_id'),
        Index('ix_cargo_filial_id', 'filial_id'),
        Index('ix_cargo_cbo', 'cbo'),
    )
    
    def __repr__(self):
        return f"<Cargo(id={self.id}, nome='{self.nome}', setor_id={self.setor_id})>"