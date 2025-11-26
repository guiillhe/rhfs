from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
import sys
from pathlib import Path

# Adicionar diretório raiz ao path
sys.path.insert(0, str(Path(__file__).parent.parent))

from models.colaborador import HistoricoSalario
from models.colaborador import Colaborador
from schemas.historico_salario_schema import HistoricoSalarioCreateSchema, HistoricoSalarioUpdateSchema

class HistoricoSalarioService:
    """Lógica de negócio para Histórico de Salários"""
    
    @staticmethod
    def validar_colaborador_existe(db: Session, colaborador_id: int) -> Colaborador:
        """Valida se colaborador existe"""
        colaborador = db.query(Colaborador).filter(
            Colaborador.id == colaborador_id
        ).first()
        
        if not colaborador:
            raise ValueError(f"Colaborador {colaborador_id} não encontrado")
        
        return colaborador
    
    @staticmethod
    def calcular_percentual_alteracao(salario_anterior: float, salario_novo: float) -> float:
        """Calcula o percentual de alteração salarial"""
        if salario_anterior == 0:
            return 0.0
        
        percentual = ((salario_novo - salario_anterior) / salario_anterior) * 100
        return round(percentual, 2)
    
    @staticmethod
    def criar_historico_salario(db: Session, historico_schema: HistoricoSalarioCreateSchema) -> HistoricoSalario:
        """Cria novo registro de histórico salarial"""
        try:
            # Validar colaborador
            colaborador = HistoricoSalarioService.validar_colaborador_existe(db, historico_schema.colaborador_id)
            
            # Validar que salário novo é diferente do anterior
            if historico_schema.salario_novo == historico_schema.salario_anterior:
                raise ValueError("Novo salário não pode ser igual ao anterior")
            
            historico = HistoricoSalario(
                colaborador_id=historico_schema.colaborador_id,
                salario_anterior=historico_schema.salario_anterior,
                salario_novo=historico_schema.salario_novo,
                motivo=historico_schema.motivo,
                usuario_alteracao=historico_schema.usuario_alteracao,
                data_vigencia=datetime.utcnow()
            )
            
            # Atualizar salário atual do colaborador
            colaborador.salario_atual = historico_schema.salario_novo
            
            db.add(historico)
            db.commit()
            db.refresh(historico)
            return historico
        
        except ValueError as e:
            db.rollback()
            raise e
        except IntegrityError as e:
            db.rollback()
            raise ValueError("Erro de integridade ao criar histórico")
        except Exception as e:
            db.rollback()
            raise Exception(f"Erro ao criar histórico salarial: {str(e)}")
    
    @staticmethod
    def obter_historico(db: Session, historico_id: int) -> HistoricoSalario:
        """Obtém registro de histórico salarial por ID"""
        historico = db.query(HistoricoSalario).filter(
            HistoricoSalario.id == historico_id
        ).first()
        
        if not historico:
            raise ValueError(f"Histórico {historico_id} não encontrado")
        
        return historico
    
    @staticmethod
    def listar_historicos(db: Session, skip: int = 0, limit: int = 100) -> list:
        """Lista todos os históricos de salários"""
        return db.query(HistoricoSalario).order_by(
            HistoricoSalario.data_vigencia.desc()
        ).offset(skip).limit(limit).all()
    
    @staticmethod
    def listar_por_colaborador(db: Session, colaborador_id: int) -> list:
        """Lista histórico salarial de um colaborador específico"""
        # Validar colaborador
        HistoricoSalarioService.validar_colaborador_existe(db, colaborador_id)
        
        return db.query(HistoricoSalario).filter(
            HistoricoSalario.colaborador_id == colaborador_id
        ).order_by(HistoricoSalario.data_vigencia.desc()).all()
    
    @staticmethod
    def listar_por_usuario(db: Session, usuario_alteracao: str) -> list:
        """Lista históricos alterados por um usuário específico"""
        return db.query(HistoricoSalario).filter(
            HistoricoSalario.usuario_alteracao == usuario_alteracao
        ).order_by(HistoricoSalario.data_vigencia.desc()).all()
    
    @staticmethod
    def listar_por_periodo(db: Session, data_inicio: datetime, data_fim: datetime) -> list:
        """Lista históricos dentro de um período"""
        return db.query(HistoricoSalario).filter(
            HistoricoSalario.data_vigencia >= data_inicio,
            HistoricoSalario.data_vigencia <= data_fim
        ).order_by(HistoricoSalario.data_vigencia.desc()).all()
    
    @staticmethod
    def obter_ultimo_historico(db: Session, colaborador_id: int) -> HistoricoSalario:
        """Obtém o último histórico salarial de um colaborador"""
        # Validar colaborador
        HistoricoSalarioService.validar_colaborador_existe(db, colaborador_id)
        
        historico = db.query(HistoricoSalario).filter(
            HistoricoSalario.colaborador_id == colaborador_id
        ).order_by(HistoricoSalario.data_vigencia.desc()).first()
        
        if not historico:
            raise ValueError(f"Nenhum histórico salarial encontrado para colaborador {colaborador_id}")
        
        return historico
    
    @staticmethod
    def atualizar_historico(db: Session, historico_id: int, historico_schema: HistoricoSalarioUpdateSchema) -> HistoricoSalario:
        """Atualiza registro de histórico salarial"""
        try:
            historico = HistoricoSalarioService.obter_historico(db, historico_id)
            
            # Permitir atualização apenas de campos não críticos
            for campo, valor in historico_schema.model_dump(exclude_unset=True).items():
                setattr(historico, campo, valor)
            
            historico.data_atualizacao = datetime.utcnow()
            db.commit()
            db.refresh(historico)
            return historico
        
        except ValueError as e:
            db.rollback()
            raise e
        except Exception as e:
            db.rollback()
            raise Exception(f"Erro ao atualizar histórico salarial: {str(e)}")
    
    @staticmethod
    def deletar_historico(db: Session, historico_id: int) -> dict:
        """Delete de histórico salarial"""
        try:
            historico = HistoricoSalarioService.obter_historico(db, historico_id)
            
            # Validação: não permitir deletar se não há outro registro anterior
            count_anteriores = db.query(HistoricoSalario).filter(
                HistoricoSalario.colaborador_id == historico.colaborador_id,
                HistoricoSalario.data_vigencia < historico.data_vigencia
            ).count()
            
            if count_anteriores == 0:
                raise ValueError("Não é possível deletar o único histórico salarial do colaborador")
            
            db.delete(historico)
            db.commit()
            return {"mensagem": f"Histórico {historico_id} deletado com sucesso"}
        except Exception as e:
            db.rollback()
            raise Exception(f"Erro ao deletar histórico salarial: {str(e)}")
    
    @staticmethod
    def obter_estatisticas_salarial(db: Session, colaborador_id: int) -> dict:
        """Obtém estatísticas salariais de um colaborador"""
        # Validar colaborador
        colaborador = HistoricoSalarioService.validar_colaborador_existe(db, colaborador_id)
        
        historicos = db.query(HistoricoSalario).filter(
            HistoricoSalario.colaborador_id == colaborador_id
        ).order_by(HistoricoSalario.data_vigencia).all()
        
        if not historicos:
            raise ValueError(f"Nenhum histórico salarial encontrado para colaborador {colaborador_id}")
        
        # Calcular estatísticas
        salario_inicial = historicos[0].salario_anterior
        salario_atual = colaborador.salario_atual
        total_aumentos = sum(1 for h in historicos if h.salario_novo > h.salario_anterior)
        total_reducoes = sum(1 for h in historicos if h.salario_novo < h.salario_anterior)
        
        aumentos_totais = salario_atual - salario_inicial
        percentual_total = HistoricoSalarioService.calcular_percentual_alteracao(salario_inicial, salario_atual)
        
        return {
            "colaborador_id": colaborador_id,
            "colaborador_nome": colaborador.nome_completo,
            "salario_inicial": salario_inicial,
            "salario_atual": salario_atual,
            "aumentos_totais": aumentos_totais,
            "percentual_total": percentual_total,
            "total_alteracoes": len(historicos),
            "total_aumentos": total_aumentos,
            "total_reducoes": total_reducoes,
            "primeira_data": historicos[0].data_vigencia.isoformat(),
            "ultima_data": historicos[-1].data_vigencia.isoformat()
        }
    
    @staticmethod
    def listar_aumentos_periodo(db: Session, data_inicio: datetime, data_fim: datetime) -> list:
        """Lista apenas os aumentos salariais de um período"""
        return db.query(HistoricoSalario).filter(
            HistoricoSalario.data_vigencia >= data_inicio,
            HistoricoSalario.data_vigencia <= data_fim,
            HistoricoSalario.salario_novo > HistoricoSalario.salario_anterior
        ).order_by(HistoricoSalario.data_vigencia.desc()).all()
    
    @staticmethod
    def listar_reducoes_periodo(db: Session, data_inicio: datetime, data_fim: datetime) -> list:
        """Lista apenas as reduções salariais de um período"""
        return db.query(HistoricoSalario).filter(
            HistoricoSalario.data_vigencia >= data_inicio,
            HistoricoSalario.data_vigencia <= data_fim,
            HistoricoSalario.salario_novo < HistoricoSalario.salario_anterior
        ).order_by(HistoricoSalario.data_vigencia.desc()).all()
    
    @staticmethod
    def obter_custo_folha_periodo(db: Session, data_inicio: datetime, data_fim: datetime) -> dict:
        """Calcula impacto financeiro no período"""
        historicos = db.query(HistoricoSalario).filter(
            HistoricoSalario.data_vigencia >= data_inicio,
            HistoricoSalario.data_vigencia <= data_fim
        ).all()
        
        total_aumentos = sum(
            h.salario_novo - h.salario_anterior 
            for h in historicos 
            if h.salario_novo > h.salario_anterior
        )
        
        total_reducoes = sum(
            h.salario_anterior - h.salario_novo 
            for h in historicos 
            if h.salario_novo < h.salario_anterior
        )
        
        saldo = total_aumentos - total_reducoes
        
        return {
            "periodo": {
                "inicio": data_inicio.isoformat(),
                "fim": data_fim.isoformat()
            },
            "total_alteracoes": len(historicos),
            "total_aumentos_valor": round(total_aumentos, 2),
            "total_reducoes_valor": round(total_reducoes, 2),
            "saldo_folha": round(saldo, 2),
            "impacto_mensal": round(saldo / 12, 2)
        }