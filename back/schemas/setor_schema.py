from pydantic import BaseModel, Field
from typing import Optional
import sys
from pathlib import Path

# Adicionar diretório raiz ao path
sys.path.insert(0, str(Path(__file__).parent.parent))

class SetorCreateSchema(BaseModel):
    """Schema para criar setor"""
    filial_id: int = Field(..., gt=0, description="ID da filial")
    diretoria_id: int = Field(..., gt=0, description="ID da diretoria")
    nome: str = Field(..., min_length=3, max_length=255, description="Nome do setor")
    descricao: Optional[str] = Field(None, max_length=1000, description="Descrição do setor")
    gerente_id: Optional[int] = Field(None, gt=0, description="ID do gerente")
    
    class Config:
        use_enum_values = True

class SetorUpdateSchema(BaseModel):
    """Schema para atualizar setor"""
    filial_id: Optional[int] = Field(None, gt=0)
    diretoria_id: Optional[int] = Field(None, gt=0)
    nome: Optional[str] = Field(None, min_length=3, max_length=255)
    descricao: Optional[str] = Field(None, max_length=1000)
    gerente_id: Optional[int] = Field(None, gt=0)
    ativo: Optional[bool] = None
    
    class Config:
        use_enum_values = True

class SetorResponseSchema(BaseModel):
    """Schema de resposta"""
    id: int
    filial_id: int
    filial_nome: Optional[str]
    diretoria_id: int
    diretoria_nome: Optional[str]
    nome: str
    descricao: Optional[str]
    gerente_id: Optional[int]
    gerente_nome: Optional[str]
    ativo: bool
    data_criacao: str
    data_atualizacao: str
    
    class Config:
        from_attributes = True