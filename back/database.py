import sys
from pathlib import Path
from datetime import datetime, timedelta
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
sys.path.insert(0, str(Path(__file__).parent.parent))
from pupulate_database import *
from models import (
    Base,
    Filial,
    Diretoria,
    Setor,
    Cargo,
    Colaborador,
    HistoricoSalario,
    HistoricoCargo,
    Carreira,
    EstadoEnum,
    StatusColaboradorEnum,
    SenioridadeEnum,
    TipoMovimentacaoEnum
)

# Configuração do banco
DATABASE_URL = "sqlite:///./headcount.db"
engine = create_engine(DATABASE_URL, echo=False)
SessionLocal = sessionmaker(bind=engine)

def criar_tabelas():
    """Cria todas as tabelas no banco"""
    print("📋 Criando tabelas...")
    Base.metadata.create_all(bind=engine)
    print("✅ Tabelas criadas com sucesso!\n")

def main():
    """Função principal de inicialização"""
    print("\n" + "="*60)
    print("🚀 INICIALIZANDO BANCO DE DADOS - DEADCOUNT.DB")
    print("="*60 + "\n")
    
    try:
        # Criar tabelas
        criar_tabelas()
        
        # Obter session
        db = SessionLocal()
        
        # Popular dados em ordem (respeitar FKs)
        filiais = popular_filiais(db)
        diretorias = popular_diretorias(db, filiais)
        setores = popular_setores(db, filiais, diretorias)
        cargos = popular_cargos(db, filiais, diretorias, setores)
        colaboradores = popular_colaboradores(db, filiais, diretorias, setores, cargos)
        popular_historico_salarios(db, colaboradores)
        popular_historico_cargos(db, colaboradores, cargos)
        popular_carreiras(db, colaboradores)
        
        db.close()
        
        print("="*60)
        print("✅ BANCO DE DADOS INICIALIZADO COM SUCESSO!")
        print("📊 Arquivo: deadcount.db")
        print("="*60 + "\n")
        
    except Exception as e:
        print(f"\n❌ ERRO ao inicializar banco de dados: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()