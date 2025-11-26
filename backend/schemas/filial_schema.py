from pydantic import BaseModel, Field, field_validator
from typing import Optional
from enum import Enum
import sys
from pathlib import Path
import re

# Adicionar diretório raiz ao path
sys.path.insert(0, str(Path(__file__).parent.parent))

# Import absoluto
from models.organizacao import EstadoEnum

class FilialCreateSchema(BaseModel):
    """Schema para criar filial"""
    nome: str = Field(..., min_length=3, max_length=255)
    cidade: str = Field(..., min_length=2, max_length=255)
    estado: EstadoEnum
    cep: Optional[str] = Field(None, pattern=r"^\d{5}-?\d{3}$")
    endereco: Optional[str] = Field(None, max_length=500)
    telefone: Optional[str] = Field(None, pattern=r"^\(\d{2}\)\s\d{4,5}-\d{4}$")
    email: Optional[str] = Field(None, pattern=r"^[\w\.-]+@[\w\.-]+\.\w+$")
    
    class Config:
        use_enum_values = True

class FilialUpdateSchema(BaseModel):
    """Schema para atualizar filial"""
    nome: Optional[str] = Field(None, min_length=3, max_length=255)
    cidade: Optional[str] = Field(None, min_length=2, max_length=255)
    estado: Optional[EstadoEnum] = None
    cep: Optional[str] = Field(None, pattern=r"^\d{5}-?\d{3}$")
    endereco: Optional[str] = Field(None, max_length=500)
    telefone: Optional[str] = Field(None, pattern=r"^\(\d{2}\)\s\d{4,5}-\d{4}$")
    email: Optional[str] = Field(None, pattern=r"^[\w\.-]+@[\w\.-]+\.\w+$")
    ativo: Optional[bool] = None
    
    class Config:
        use_enum_values = True

class FilialResponseSchema(BaseModel):
    """Schema de resposta"""
    id: int
    nome: str
    cidade: str
    estado: str
    cep: Optional[str]
    endereco: Optional[str]
    telefone: Optional[str]
    email: Optional[str]
    ativo: bool
    data_criacao: str
    data_atualizacao: str
    
    class Config:
        from_attributes = True