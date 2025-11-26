from pydantic import BaseModel, Field
from typing import Optional
import sys
from pathlib import Path

# Adicionar diretório raiz ao path
sys.path.insert(0, str(Path(__file__).parent.parent))

class CargoCreateSchema(BaseModel):
    """Schema para criar cargo"""
    filial_id: int = Field(..., gt=0, description="ID da filial")
    diretoria_id: int = Field(..., gt=0, description="ID da diretoria")
    setor_id: int = Field(..., gt=0, description="ID do setor")
    nome: str = Field(..., min_length=3, max_length=255, description="Nome do cargo")
    descricao: Optional[str] = Field(None, max_length=1000, description="Descrição do cargo")
    cbo: Optional[str] = Field(None, max_length=10, description="Código CBO")
    quantidade_prevista: int = Field(default=1, gt=0, description="Quantidade de vagas previstas")
    salario_minimo: float = Field(default=0.0, ge=0, description="Salário mínimo")
    salario_maximo: float = Field(default=0.0, ge=0, description="Salário máximo")
    
    class Config:
        use_enum_values = True

class CargoUpdateSchema(BaseModel):
    """Schema para atualizar cargo"""
    filial_id: Optional[int] = Field(None, gt=0)
    diretoria_id: Optional[int] = Field(None, gt=0)
    setor_id: Optional[int] = Field(None, gt=0)
    nome: Optional[str] = Field(None, min_length=3, max_length=255)
    descricao: Optional[str] = Field(None, max_length=1000)
    cbo: Optional[str] = Field(None, max_length=10)
    quantidade_prevista: Optional[int] = Field(None, gt=0)
    salario_minimo: Optional[float] = Field(None, ge=0)
    salario_maximo: Optional[float] = Field(None, ge=0)
    ativo: Optional[bool] = None
    
    class Config:
        use_enum_values = True

class CargoResponseSchema(BaseModel):
    """Schema de resposta"""
    id: int
    filial_id: int
    filial_nome: Optional[str]
    diretoria_id: int
    diretoria_nome: Optional[str]
    setor_id: int
    setor_nome: Optional[str]
    nome: str
    descricao: Optional[str]
    cbo: Optional[str]
    quantidade_prevista: int
    salario_minimo: float
    salario_maximo: float
    ativo: bool
    data_criacao: str
    data_atualizacao: str
    
    class Config:
        from_attributes = True