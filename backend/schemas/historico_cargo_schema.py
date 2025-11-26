from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional
from enum import Enum

class MotivoAlteracaoCargo(str, Enum):
    PROMOCAO = "promocao"
    REAJUSTE = "reajuste" 
    TRANSFERENCIA = "transferencia"
    DEMISSAO = "demissao"
    CONTRATACAO = "contratacao"
    OUTRO = "outro"

class HistoricoCargoBaseSchema(BaseModel):
    """Schema base para histórico de cargos"""
    colaborador_id: int = Field(..., gt=0, description="ID do colaborador")
    cargo_anterior_id: Optional[int] = Field(None, gt=0, description="ID do cargo anterior")
    cargo_novo_id: int = Field(..., gt=0, description="ID do novo cargo")
    data_inicio: Optional[datetime] = Field(None, description="Data de início no novo cargo")
    data_saida: Optional[datetime] = Field(None, description="Data de saída do cargo anterior")
    motivo: Optional[MotivoAlteracaoCargo] = Field(None, description="Motivo da alteração")
    usuario_alteracao: Optional[str] = Field(None, max_length=255, description="Usuário que realizou a alteração")
    
    class Config:
        use_enum_values = True
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

class HistoricoCargoCreateSchema(HistoricoCargoBaseSchema):
    """Schema para criar registro de histórico de cargo"""
    pass

class HistoricoCargoUpdateSchema(BaseModel):
    """Schema para atualizar histórico de cargo"""
    data_saida: Optional[datetime] = None
    motivo: Optional[MotivoAlteracaoCargo] = None
    usuario_alteracao: Optional[str] = Field(None, max_length=255)
    
    class Config:
        use_enum_values = True

class HistoricoCargoResponseSchema(HistoricoCargoBaseSchema):
    """Schema de resposta para histórico de cargo"""
    id: int
    colaborador_nome: Optional[str] = None
    cargo_anterior_nome: Optional[str] = None
    cargo_novo_nome: Optional[str] = None
    tempo_cargo_anterior: Optional[str] = None
    data_criacao: datetime
    data_atualizacao: Optional[datetime] = None
    
    class Config:
        from_attributes = True