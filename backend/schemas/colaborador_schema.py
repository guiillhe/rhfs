from pydantic import BaseModel, Field, EmailStr
from typing import Optional
from enum import Enum
import sys
from pathlib import Path
from datetime import date

# Adicionar diretório raiz ao path
sys.path.insert(0, str(Path(__file__).parent.parent))

class StatusEnum(str, Enum):
    """Status do colaborador"""
    ativo = "ativo"
    vaga = "vaga"
    inativo = "inativo"
    afastado = "afastado"

class ColaboradorCreateSchema(BaseModel):
    """Schema para criar colaborador"""
    cargo_id: int = Field(..., gt=0, description="ID do cargo")
    nome_completo: str = Field(..., min_length=3, max_length=255, description="Nome completo")
    documento: str = Field(..., min_length=11, max_length=20, description="CPF/CNPJ")
    data_nascimento: Optional[date] = Field(None, description="Data de nascimento")
    email: EmailStr = Field(..., description="Email corporativo")
    telefone: Optional[str] = Field(None, max_length=20, description="Telefone")
    endereco: Optional[str] = Field(None, max_length=500, description="Endereço")
    cidade: Optional[str] = Field(None, max_length=100, description="Cidade")
    estado: Optional[str] = Field(None, max_length=2, description="Estado (UF)")
    admissao: date = Field(..., description="Data de admissão")
    salario_atual: float = Field(default=0.0, ge=0, description="Salário atual")
    status: StatusEnum = Field(default=StatusEnum.ativo, description="Status do colaborador")
    
    class Config:
        use_enum_values = True

class ColaboradorUpdateSchema(BaseModel):
    """Schema para atualizar colaborador"""
    cargo_id: Optional[int] = Field(None, gt=0)
    nome_completo: Optional[str] = Field(None, min_length=3, max_length=255)
    documento: Optional[str] = Field(None, min_length=11, max_length=20)
    data_nascimento: Optional[date] = None
    email: Optional[EmailStr] = None
    telefone: Optional[str] = Field(None, max_length=20)
    endereco: Optional[str] = Field(None, max_length=500)
    cidade: Optional[str] = Field(None, max_length=100)
    estado: Optional[str] = Field(None, max_length=2)
    admissao: Optional[date] = None
    salario_atual: Optional[float] = Field(None, ge=0)
    status: Optional[StatusEnum] = None
    
    class Config:
        use_enum_values = True

class ColaboradorResponseSchema(BaseModel):
    """Schema de resposta"""
    id: int
    cargo_id: int
    cargo_nome: Optional[str]
    setor_id: Optional[int]
    setor_nome: Optional[str]
    nome_completo: str
    documento: str
    data_nascimento: Optional[str]
    email: str
    telefone: Optional[str]
    endereco: Optional[str]
    cidade: Optional[str]
    estado: Optional[str]
    admissao: str
    salario_atual: float
    status: str
    anos_empresa: Optional[float]
    senioridade: Optional[str]
    data_criacao: str
    data_atualizacao: str
    
    class Config:
        from_attributes = True