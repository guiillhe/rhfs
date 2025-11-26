from datetime import datetime
from sqlalchemy import Column, Integer, ForeignKey, DateTime, String, Enum, Index
from sqlalchemy.orm import relationship
from models.base import BaseModel
import enum

class TipoMovimentacaoEnum(str, enum.Enum):
    """Tipos de movimentação na carreira"""
    promocao = "promocao"
    transferencia = "transferencia"
    demissao = "demissao"
    admissao = "admissao"
    retorno = "retorno"
    afastamento = "afastamento"
    encerramento = "encerramento"

class Carreira(BaseModel):
    """Histórico de carreira do colaborador"""
    
    __tablename__ = 'carreiras'
    
    colaborador_id = Column(Integer, ForeignKey('colaboradores.id', ondelete='CASCADE'), nullable=False, index=True)
    tipo_movimentacao = Column(Enum(TipoMovimentacaoEnum), nullable=False, index=True)
    data_inicio = Column(DateTime, nullable=False, default=datetime.utcnow, index=True)
    data_saida = Column(DateTime, nullable=True, index=True)
    descricao = Column(String(1000), nullable=True)
    notas = Column(String(1000), nullable=True)
    
    # Relationships
    colaborador = relationship("Colaborador", back_populates="carreiras")
    
    __table_args__ = (
        Index('ix_carreira_colaborador_id', 'colaborador_id'),
        Index('ix_carreira_data_inicio', 'data_inicio'),
    )
    
    def __repr__(self):
        return f"<Carreira(id={self.id}, colaborador_id={self.colaborador_id}, tipo='{self.tipo_movimentacao.value}')>"