from pydantic import BaseModel, Field
from typing import Optional
import sys
from pathlib import Path

# Adicionar diretório raiz ao path
sys.path.insert(0, str(Path(__file__).parent.parent))

class DiretoriaCreateSchema(BaseModel):
    """Schema para criar diretoria"""
    filial_id: int = Field(..., gt=0)
    nome: str = Field(..., min_length=3, max_length=255)
    descricao: Optional[str] = Field(None, max_length=1000)
    diretor_id: Optional[int] = Field(None, gt=0)
    
    class Config:
        use_enum_values = True

class DiretoriaUpdateSchema(BaseModel):
    """Schema para atualizar diretoria"""
    filial_id: Optional[int] = Field(None, gt=0)
    nome: Optional[str] = Field(None, min_length=3, max_length=255)
    descricao: Optional[str] = Field(None, max_length=1000)
    diretor_id: Optional[int] = Field(None, gt=0)
    ativo: Optional[bool] = None
    
    class Config:
        use_enum_values = True

class DiretoriaResponseSchema(BaseModel):
    """Schema de resposta"""
    id: int
    filial_id: int
    nome: str
    descricao: Optional[str]
    diretor_id: Optional[int]
    diretor_nome: Optional[str]
    ativo: bool
    data_criacao: str
    data_atualizacao: str
    
    class Config:
        from_attributes = True