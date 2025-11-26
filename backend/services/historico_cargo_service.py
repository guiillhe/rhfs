from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from typing import List, Optional, Dict, Any
from models.colaborador import HistoricoCargo, Colaborador
from models.organizacao import Cargo
from schemas.historico_cargo_schema import (
    HistoricoCargoCreateSchema, 
    HistoricoCargoUpdateSchema,
    MotivoAlteracaoCargo
)

class HistoricoCargoService:
    """Lógica de negócio para Histórico de Cargos"""
    
    @staticmethod
    def validar_colaborador_existe(db: Session, colaborador_id: int) -> Colaborador:
        """Valida se colaborador existe"""
        colaborador = db.query(Colaborador).filter(Colaborador.id == colaborador_id).first()
        if not colaborador:
            raise ValueError(f"Colaborador {colaborador_id} não encontrado")
        return colaborador
    
    @staticmethod
    def validar_cargo_existe(db: Session, cargo_id: int) -> Cargo:
        """Valida se cargo existe"""
        cargo = db.query(Cargo).filter(Cargo.id == cargo_id).first()
        if not cargo:
            raise ValueError(f"Cargo {cargo_id} não encontrado")
        return cargo
    
    @staticmethod
    def calcular_tempo_cargo(data_inicio: datetime, data_saida: Optional[datetime] = None) -> str:
        """Calcula tempo em um cargo"""
        fim = data_saida or datetime.utcnow()
        diferenca = fim - data_inicio
        
        anos = diferenca.days // 365
        meses = (diferenca.days % 365) // 30
        dias = (diferenca.days % 365) % 30
        
        if anos > 0:
            return f"{anos} ano(s), {meses} mes(es)"
        elif meses > 0:
            return f"{meses} mes(es), {dias} dia(s)"
        else:
            return f"{dias} dia(s)"
    
    @staticmethod
    def criar_historico_cargo(db: Session, historico_schema: HistoricoCargoCreateSchema) -> HistoricoCargo:
        """Cria novo registro no histórico de cargos"""
        try:
            # Validar entidades
            colaborador = HistoricoCargoService.validar_colaborador_existe(db, historico_schema.colaborador_id)
            cargo_novo = HistoricoCargoService.validar_cargo_existe(db, historico_schema.cargo_novo_id)
            
            if historico_schema.cargo_anterior_id:
                HistoricoCargoService.validar_cargo_existe(db, historico_schema.cargo_anterior_id)
            
            # Buscar histórico ativo atual
            historico_ativo = db.query(HistoricoCargo).filter(
                and_(
                    HistoricoCargo.colaborador_id == historico_schema.colaborador_id,
                    HistoricoCargo.data_saida.is_(None)
                )
            ).first()
            
            # Fechar histórico ativo se existir
            if historico_ativo:
                historico_ativo.data_saida = historico_schema.data_inicio or datetime.utcnow()
                db.add(historico_ativo)
            
            # Criar novo histórico
            db_historico = HistoricoCargo(
                colaborador_id=historico_schema.colaborador_id,
                cargo_anterior_id=historico_schema.cargo_anterior_id,
                cargo_novo_id=historico_schema.cargo_novo_id,
                data_inicio=historico_schema.data_inicio or datetime.utcnow(),
                motivo=historico_schema.motivo,
                usuario_alteracao=historico_schema.usuario_alteracao
            )
            
            # Atualizar cargo atual do colaborador
            colaborador.cargo_atual_id = historico_schema.cargo_novo_id
            
            db.add(db_historico)
            db.commit()
            db.refresh(db_historico)
            return db_historico
            
        except Exception as e:
            db.rollback()
            raise e
    
    @staticmethod
    def obter_historico_por_id(db: Session, historico_id: int) -> HistoricoCargo:
        """Obtém um histórico específico por ID"""
        historico = db.query(HistoricoCargo).filter(HistoricoCargo.id == historico_id).first()
        if not historico:
            raise ValueError(f"Histórico com ID {historico_id} não encontrado")
        return historico
    
    @staticmethod
    def listar_historicos_colaborador(db: Session, colaborador_id: int, skip: int = 0, limit: int = 100) -> List[HistoricoCargo]:
        """Lista todo o histórico de cargos de um colaborador"""
        # Validar colaborador
        HistoricoCargoService.validar_colaborador_existe(db, colaborador_id)
        
        return db.query(HistoricoCargo).filter(
            HistoricoCargo.colaborador_id == colaborador_id
        ).order_by(HistoricoCargo.data_inicio.desc()).offset(skip).limit(limit).all()
    
    @staticmethod
    def obter_cargo_atual_colaborador(db: Session, colaborador_id: int) -> Optional[HistoricoCargo]:
        """Obtém o cargo atual do colaborador"""
        HistoricoCargoService.validar_colaborador_existe(db, colaborador_id)
        
        return db.query(HistoricoCargo).filter(
            and_(
                HistoricoCargo.colaborador_id == colaborador_id,
                HistoricoCargo.data_saida.is_(None)
            )
        ).first()
    
    @staticmethod
    def listar_historicos_por_periodo(db: Session, data_inicio: datetime, data_fim: datetime, skip: int = 0, limit: int = 100) -> List[HistoricoCargo]:
        """Lista históricos por período"""
        return db.query(HistoricoCargo).filter(
            and_(
                HistoricoCargo.data_inicio >= data_inicio,
                HistoricoCargo.data_inicio <= data_fim
            )
        ).order_by(HistoricoCargo.data_inicio.desc()).offset(skip).limit(limit).all()
    
    @staticmethod
    def listar_promocoes_por_periodo(db: Session, data_inicio: datetime, data_fim: datetime) -> List[HistoricoCargo]:
        """Lista apenas promoções no período"""
        return db.query(HistoricoCargo).filter(
            and_(
                HistoricoCargo.data_inicio >= data_inicio,
                HistoricoCargo.data_inicio <= data_fim,
                HistoricoCargo.motivo == MotivoAlteracaoCargo.PROMOCAO
            )
        ).order_by(HistoricoCargo.data_inicio.desc()).all()
    
    @staticmethod
    def atualizar_historico(db: Session, historico_id: int, historico_schema: HistoricoCargoUpdateSchema) -> HistoricoCargo:
        """Atualiza um registro do histórico"""
        try:
            historico = HistoricoCargoService.obter_historico_por_id(db, historico_id)
            
            # Atualizar apenas campos fornecidos
            update_data = historico_schema.dict(exclude_unset=True)
            for field, value in update_data.items():
                setattr(historico, field, value)
            
            historico.data_atualizacao = datetime.utcnow()
            
            db.add(historico)
            db.commit()
            db.refresh(historico)
            return historico
            
        except Exception as e:
            db.rollback()
            raise e
    
    @staticmethod
    def obter_estatisticas_carreira(db: Session, colaborador_id: int) -> Dict[str, Any]:
        """Obtém estatísticas de carreira de um colaborador"""
        colaborador = HistoricoCargoService.validar_colaborador_existe(db, colaborador_id)
        
        historicos = db.query(HistoricoCargo).filter(
            HistoricoCargo.colaborador_id == colaborador_id
        ).order_by(HistoricoCargo.data_inicio).all()
        
        if not historicos:
            raise ValueError(f"Nenhum histórico de cargo encontrado para colaborador {colaborador_id}")
        
        # Calcular estatísticas
        total_cargos = len(historicos)
        promocoes = sum(1 for h in historicos if h.motivo == MotivoAlteracaoCargo.PROMOCAO)
        transferencias = sum(1 for h in historicos if h.motivo == MotivoAlteracaoCargo.TRANSFERENCIA)
        
        tempo_empresa = HistoricoCargoService.calcular_tempo_cargo(historicos[0].data_inicio)
        
        cargo_atual = historicos[-1].cargo_novo.nome if historicos[-1].cargo_novo else "N/A"
        
        return {
            "colaborador_id": colaborador_id,
            "colaborador_nome": colaborador.nome_completo,
            "cargo_atual": cargo_atual,
            "total_cargos": total_cargos,
            "total_promocoes": promocoes,
            "total_transferencias": transferencias,
            "tempo_empresa": tempo_empresa,
            "primeiro_cargo": historicos[0].cargo_novo.nome if historicos[0].cargo_novo else "N/A",
            "admissao": historicos[0].data_inicio.isoformat()
        }
    
    @staticmethod
    def listar_movimentacoes_por_tipo(db: Session, motivo: MotivoAlteracaoCargo, data_inicio: datetime, data_fim: datetime) -> List[HistoricoCargo]:
        """Lista movimentações por tipo no período"""
        return db.query(HistoricoCargo).filter(
            and_(
                HistoricoCargo.data_inicio >= data_inicio,
                HistoricoCargo.data_inicio <= data_fim,
                HistoricoCargo.motivo == motivo
            )
        ).order_by(HistoricoCargo.data_inicio.desc()).all()