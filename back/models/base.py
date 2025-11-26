from datetime import datetime
from sqlalchemy.orm import declarative_base, declared_attr
from sqlalchemy import Column, Integer, DateTime, Boolean, func
from sqlalchemy.sql import expression

Base = declarative_base()

class BaseModel(Base):
    """Classe base com campos auditoria padrão"""
    
    __abstract__ = True
    
    @declared_attr
    def id(cls):
        return Column(Integer, primary_key=True, autoincrement=True)
    
    @declared_attr
    def data_criacao(cls):
        return Column(DateTime, default=datetime.utcnow, nullable=False)
    
    @declared_attr
    def data_atualizacao(cls):
        return Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    @declared_attr
    def ativo(cls):
        return Column(Boolean, server_default=expression.true(), nullable=False)