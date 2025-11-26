from pydantic import BaseModel, Field
from typing import Optional
import sys
from pathlib import Path

# Adicionar diretório raiz ao path
sys.path.insert(0, str(Path(__file__).parent.parent))

class HistoricoSalarioCreateSchema(BaseModel):
    """Schema para criar registro de histórico salarial"""
    colaborador_id: int = Field(..., gt=0, description="ID do colaborador")
    salario_anterior: float = Field(..., ge=0, description="Salário anterior")
    salario_novo: float = Field(..., ge=0, description="Novo salário")
    motivo: Optional[str] = Field(None, max_length=500, description="Motivo da alteração")
    usuario_alteracao: Optional[str] = Field(None, max_length=255, description="Usuário que realizou a alteração")
    
    class Config:
        use_enum_values = True

class HistoricoSalarioUpdateSchema(BaseModel):
    """Schema para atualizar histórico salarial"""
    motivo: Optional[str] = Field(None, max_length=500)
    usuario_alteracao: Optional[str] = Field(None, max_length=255)
    
    class Config:
        use_enum_values = True

class HistoricoSalarioResponseSchema(BaseModel):
    """Schema de resposta"""
    id: int
    colaborador_id: int
    colaborador_nome: Optional[str]
    salario_anterior: float
    salario_novo: float
    diferenca: float
    percentual_alteracao: float
    motivo: Optional[str]
    data_vigencia: str
    usuario_alteracao: Optional[str]
    data_criacao: str
    data_atualizacao: str
    
    class Config:
        from_attributes = True