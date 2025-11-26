from datetime import datetime, timedelta
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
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


def popular_filiais(db):
    """Popula tabela de filiais"""
    print("🏢 Populando Filiais...")
    
    filiais = [
        Filial(
            nome="SP - São Paulo",
            cidade="São Paulo",
            estado=EstadoEnum.SP,
            cep="01311-100",
            endereco="Av. Paulista, 1000 - Conjunto 32",
            telefone="(11) 3000-0000",
            email="sp@deadcount.com"
        ),
        Filial(
            nome="RJ - Rio de Janeiro",
            cidade="Rio de Janeiro",
            estado=EstadoEnum.RJ,
            cep="20040-020",
            endereco="Av. Rio Branco, 500 - Centro",
            telefone="(21) 3000-0000",
            email="rj@deadcount.com"
        ),
        Filial(
            nome="MG - Belo Horizonte",
            cidade="Belo Horizonte",
            estado=EstadoEnum.MG,
            cep="30130-100",
            endereco="Av. Getúlio Vargas, 1000",
            telefone="(31) 3000-0000",
            email="mg@deadcount.com"
        ),
        Filial(
            nome="BA - Salvador",
            cidade="Salvador",
            estado=EstadoEnum.BA,
            cep="40015-130",
            endereco="Av. Sete de Setembro, 3000",
            telefone="(71) 3000-0000",
            email="ba@deadcount.com"
        )
    ]
    
    db.add_all(filiais)
    db.commit()
    print(f"✅ {len(filiais)} filiais criadas!\n")
    return filiais

def popular_diretorias(db, filiais):
    """Popula tabela de diretorias"""
    print("📊 Populando Diretorias...")
    
    diretorias = [
        # SP
        Diretoria(
            filial_id=filiais[0].id,
            nome="Diretoria de Tecnologia",
            descricao="Responsável por TI, Desenvolvimento e Infraestrutura"
        ),
        Diretoria(
            filial_id=filiais[0].id,
            nome="Diretoria de Operações",
            descricao="Responsável por Processos e Logística"
        ),
        Diretoria(
            filial_id=filiais[0].id,
            nome="Diretoria de Recursos Humanos",
            descricao="Responsável por Gestão de Pessoas"
        ),
        # RJ
        Diretoria(
            filial_id=filiais[1].id,
            nome="Diretoria Comercial",
            descricao="Responsável por Vendas e Relacionamento com Clientes"
        ),
        Diretoria(
            filial_id=filiais[1].id,
            nome="Diretoria Financeira",
            descricao="Responsável por Finanças e Controladoria"
        ),
    ]
    
    db.add_all(diretorias)
    db.commit()
    print(f"✅ {len(diretorias)} diretorias criadas!\n")
    return diretorias

def popular_setores(db, filiais, diretorias):
    """Popula tabela de setores"""
    print("🏷️  Populando Setores...")
    
    setores = [
        # Tecnologia - SP
        Setor(
            filial_id=filiais[0].id,
            diretoria_id=diretorias[0].id,
            nome="Backend",
            descricao="Desenvolvimento de APIs e Serviços"
        ),
        Setor(
            filial_id=filiais[0].id,
            diretoria_id=diretorias[0].id,
            nome="Frontend",
            descricao="Desenvolvimento de Interfaces Web e Mobile"
        ),
        Setor(
            filial_id=filiais[0].id,
            diretoria_id=diretorias[0].id,
            nome="DevOps",
            descricao="Infraestrutura e Deployment"
        ),
        Setor(
            filial_id=filiais[0].id,
            diretoria_id=diretorias[0].id,
            nome="QA",
            descricao="Qualidade e Testes Automatizados"
        ),
        # Operações - SP
        Setor(
            filial_id=filiais[0].id,
            diretoria_id=diretorias[1].id,
            nome="Logística",
            descricao="Gestão de Distribuição"
        ),
        Setor(
            filial_id=filiais[0].id,
            diretoria_id=diretorias[1].id,
            nome="Processos",
            descricao="Otimização de Processos"
        ),
        # RH - SP
        Setor(
            filial_id=filiais[0].id,
            diretoria_id=diretorias[2].id,
            nome="Recrutamento",
            descricao="Seleção e Contratação"
        ),
        Setor(
            filial_id=filiais[0].id,
            diretoria_id=diretorias[2].id,
            nome="Desenvolvimento",
            descricao="Treinamento e Desenvolvimento"
        ),
        # Comercial - RJ
        Setor(
            filial_id=filiais[1].id,
            diretoria_id=diretorias[3].id,
            nome="Vendas Diretas",
            descricao="Equipe de Vendas B2B"
        ),
        # Financeira - RJ
        Setor(
            filial_id=filiais[1].id,
            diretoria_id=diretorias[4].id,
            nome="Controladoria",
            descricao="Controle e Auditoria"
        ),
    ]
    
    db.add_all(setores)
    db.commit()
    print(f"✅ {len(setores)} setores criados!\n")
    return setores

def popular_cargos(db, filiais, diretorias, setores):
    """Popula tabela de cargos"""
    print("💼 Populando Cargos...")
    
    cargos = [
        # Backend
        Cargo(
            filial_id=filiais[0].id,
            diretoria_id=diretorias[0].id,
            setor_id=setores[0].id,
            nome="Desenvolvedor Sênior Backend",
            descricao="Desenvolvimento de APIs em Python/Node.js",
            cbo="2161-05",
            quantidade_prevista=3,
            salario_minimo=8000.00,
            salario_maximo=12000.00
        ),
        Cargo(
            filial_id=filiais[0].id,
            diretoria_id=diretorias[0].id,
            setor_id=setores[0].id,
            nome="Desenvolvedor Pleno Backend",
            descricao="Desenvolvimento e Manutenção de Serviços",
            cbo="2161-05",
            quantidade_prevista=5,
            salario_minimo=5000.00,
            salario_maximo=8000.00
        ),
        Cargo(
            filial_id=filiais[0].id,
            diretoria_id=diretorias[0].id,
            setor_id=setores[0].id,
            nome="Desenvolvedor Júnior Backend",
            descricao="Apoio no Desenvolvimento de Serviços",
            cbo="2161-05",
            quantidade_prevista=7,
            salario_minimo=2500.00,
            salario_maximo=4000.00
        ),
        # Frontend
        Cargo(
            filial_id=filiais[0].id,
            diretoria_id=diretorias[0].id,
            setor_id=setores[1].id,
            nome="Desenvolvedor Sênior Frontend",
            descricao="Desenvolvimento de UIs em React/Vue",
            cbo="2161-05",
            quantidade_prevista=2,
            salario_minimo=8000.00,
            salario_maximo=12000.00
        ),
        # DevOps
        Cargo(
            filial_id=filiais[0].id,
            diretoria_id=diretorias[0].id,
            setor_id=setores[2].id,
            nome="Engenheiro DevOps",
            descricao="Infraestrutura, CI/CD e Deployment",
            cbo="2165-02",
            quantidade_prevista=2,
            salario_minimo=7000.00,
            salario_maximo=11000.00
        ),
        # QA
        Cargo(
            filial_id=filiais[0].id,
            diretoria_id=diretorias[0].id,
            setor_id=setores[3].id,
            nome="QA Engineer",
            descricao="Testes Automatizados e Garantia de Qualidade",
            cbo="2161-05",
            quantidade_prevista=3,
            salario_minimo=4500.00,
            salario_maximo=7000.00
        ),
        # Operações
        Cargo(
            filial_id=filiais[0].id,
            diretoria_id=diretorias[1].id,
            setor_id=setores[4].id,
            nome="Coordenador de Logística",
            descricao="Coordenação de Distribuição",
            cbo="4141-05",
            quantidade_prevista=2,
            salario_minimo=4000.00,
            salario_maximo=6000.00
        ),
        # Comercial
        Cargo(
            filial_id=filiais[1].id,
            diretoria_id=diretorias[3].id,
            setor_id=setores[8].id,
            nome="Gerente de Vendas",
            descricao="Liderança da Equipe Comercial",
            cbo="1410-05",
            quantidade_prevista=1,
            salario_minimo=6000.00,
            salario_maximo=10000.00
        ),
    ]
    
    db.add_all(cargos)
    db.commit()
    print(f"✅ {len(cargos)} cargos criados!\n")
    return cargos

def popular_colaboradores(db, filiais, diretorias, setores, cargos):
    """Popula tabela de colaboradores"""
    print("👥 Populando Colaboradores...")
    
    # Data base para admissão
    hoje = datetime.utcnow()
    
    colaboradores = [
        # Backend
        Colaborador(
            documento="12345678901",
            nome="João",
            sobrenome="Silva",
            email="joao.silva@deadcount.com",
            telefone="(11) 98765-4321",
            endereco="Av. Paulista, 1000",
            cidade="São Paulo",
            estado=EstadoEnum.SP,
            filial_id=filiais[0].id,
            diretoria_id=diretorias[0].id,
            setor_id=setores[0].id,
            cargo_id=cargos[0].id,
            documento_admissao=(hoje - timedelta(days=1825)).date(),
            admissao=hoje - timedelta(days=1825),
            salario_atual=10500.00,
            status=StatusColaboradorEnum.ativo,
            senioridade=SenioridadeEnum.senior,
            afastado=False,
            desligado=False,
            repor=False,
            inativo=False
        ),
        Colaborador(
            documento="12345678902",
            nome="Maria",
            sobrenome="Santos",
            email="maria.santos@deadcount.com",
            telefone="(11) 98765-4322",
            endereco="Rua das Flores, 200",
            cidade="São Paulo",
            estado=EstadoEnum.SP,
            filial_id=filiais[0].id,
            diretoria_id=diretorias[0].id,
            setor_id=setores[0].id,
            cargo_id=cargos[1].id,
            documento_admissao=(hoje - timedelta(days=730)).date(),
            admissao=hoje - timedelta(days=730),
            salario_atual=6500.00,
            status=StatusColaboradorEnum.ativo,
            senioridade=SenioridadeEnum.pleno,
            afastado=False,
            desligado=False,
            repor=False,
            inativo=False
        ),
        Colaborador(
            documento="12345678903",
            nome="Pedro",
            sobrenome="Costa",
            email="pedro.costa@deadcount.com",
            telefone="(11) 98765-4323",
            endereco="Rua Azul, 300",
            cidade="São Paulo",
            estado=EstadoEnum.SP,
            filial_id=filiais[0].id,
            diretoria_id=diretorias[0].id,
            setor_id=setores[0].id,
            cargo_id=cargos[2].id,
            documento_admissao=(hoje - timedelta(days=180)).date(),
            admissao=hoje - timedelta(days=180),
            salario_atual=3200.00,
            status=StatusColaboradorEnum.ativo,
            senioridade=SenioridadeEnum.junior,
            afastado=False,
            desligado=False,
            repor=False,
            inativo=False
        ),
        # Frontend
        Colaborador(
            documento="12345678904",
            nome="Ana",
            sobrenome="Oliveira",
            email="ana.oliveira@deadcount.com",
            telefone="(11) 98765-4324",
            endereco="Rua Verde, 400",
            cidade="São Paulo",
            estado=EstadoEnum.SP,
            filial_id=filiais[0].id,
            diretoria_id=diretorias[0].id,
            setor_id=setores[1].id,
            cargo_id=cargos[3].id,
            documento_admissao=(hoje - timedelta(days=1095)).date(),
            admissao=hoje - timedelta(days=1095),
            salario_atual=9500.00,
            status=StatusColaboradorEnum.ativo,
            senioridade=SenioridadeEnum.senior,
            afastado=False,
            desligado=False,
            repor=False,
            inativo=False
        ),
        # DevOps
        Colaborador(
            documento="12345678905",
            nome="Carlos",
            sobrenome="Martins",
            email="carlos.martins@deadcount.com",
            telefone="(11) 98765-4325",
            endereco="Rua DevOps, 500",
            cidade="São Paulo",
            estado=EstadoEnum.SP,
            filial_id=filiais[0].id,
            diretoria_id=diretorias[0].id,
            setor_id=setores[2].id,
            cargo_id=cargos[4].id,
            documento_admissao=(hoje - timedelta(days=1460)).date(),
            admissao=hoje - timedelta(days=1460),
            salario_atual=8500.00,
            status=StatusColaboradorEnum.ativo,
            senioridade=SenioridadeEnum.senior,
            afastado=False,
            desligado=False,
            repor=False,
            inativo=False
        ),
        # QA
        Colaborador(
            documento="12345678906",
            nome="Lucia",
            sobrenome="Ferreira",
            email="lucia.ferreira@deadcount.com",
            telefone="(11) 98765-4326",
            endereco="Rua QA, 600",
            cidade="São Paulo",
            estado=EstadoEnum.SP,
            filial_id=filiais[0].id,
            diretoria_id=diretorias[0].id,
            setor_id=setores[3].id,
            cargo_id=cargos[5].id,
            documento_admissao=(hoje - timedelta(days=365)).date(),
            admissao=hoje - timedelta(days=365),
            salario_atual=5500.00,
            status=StatusColaboradorEnum.ativo,
            senioridade=SenioridadeEnum.pleno,
            afastado=False,
            desligado=False,
            repor=False,
            inativo=False
        ),
        # RH - Desligado
        Colaborador(
            documento="12345678907",
            nome="Roberto",
            sobrenome="Alves",
            email="roberto.alves@deadcount.com",
            telefone="(11) 98765-4327",
            endereco="Rua RH, 700",
            cidade="São Paulo",
            estado=EstadoEnum.SP,
            filial_id=filiais[0].id,
            diretoria_id=diretorias[2].id,
            setor_id=setores[6].id,
            cargo_id=cargos[0].id,
            documento_admissao=(hoje - timedelta(days=730)).date(),
            admissao=hoje - timedelta(days=730),
            data_desligamento=hoje - timedelta(days=30),
            salario_atual=0.00,
            status=StatusColaboradorEnum.desligado,
            senioridade=SenioridadeEnum.pleno,
            afastado=False,
            desligado=True,
            repor=False,
            inativo=False
        ),
        # Comercial - Afastado
        Colaborador(
            documento="12345678908",
            nome="Fernanda",
            sobrenome="Rocha",
            email="fernanda.rocha@deadcount.com",
            telefone="(21) 98765-4328",
            endereco="Av. Rio Branco, 500",
            cidade="Rio de Janeiro",
            estado=EstadoEnum.RJ,
            filial_id=filiais[1].id,
            diretoria_id=diretorias[3].id,
            setor_id=setores[8].id,
            cargo_id=cargos[7].id,
            documento_admissao=(hoje - timedelta(days=1825)).date(),
            admissao=hoje - timedelta(days=1825),
            salario_atual=7500.00,
            status=StatusColaboradorEnum.afastado,
            senioridade=SenioridadeEnum.senior,
            afastado=True,
            desligado=False,
            repor=False,
            inativo=False
        ),
        # Adicional para MG
        Colaborador(
            documento="12345678909",
            nome="Bruna",
            sobrenome="Mendes",
            email="bruna.mendes@deadcount.com",
            telefone="(31) 98888-1234",
            endereco="Av. Getúlio Vargas, 1000",
            cidade="Belo Horizonte",
            estado=EstadoEnum.MG,
            filial_id=filiais[2].id,
            diretoria_id=None,
            setor_id=None,
            cargo_id=None,
            documento_admissao=(hoje - timedelta(days=400)).date(),
            admissao=hoje - timedelta(days=400),
            salario_atual=4200.00,
            status=StatusColaboradorEnum.ativo,
            senioridade=SenioridadeEnum.junior,
            afastado=False,
            desligado=False,
            repor=False,
            inativo=False
        ),
        # Adicional para BA
        Colaborador(
            documento="12345678910",
            nome="Paulo",
            sobrenome="Souza",
            email="paulo.souza@deadcount.com",
            telefone="(71) 97777-5678",
            endereco="Av. Sete de Setembro, 3000",
            cidade="Salvador",
            estado=EstadoEnum.BA,
            filial_id=filiais[3].id,
            diretoria_id=None,
            setor_id=None,
            cargo_id=None,
            documento_admissao=(hoje - timedelta(days=200)).date(),
            admissao=hoje - timedelta(days=200),
            salario_atual=3800.00,
            status=StatusColaboradorEnum.ativo,
            senioridade=SenioridadeEnum.pleno,
            afastado=False,
            desligado=False,
            repor=False,
            inativo=False
        ),
    ]
    
    db.add_all(colaboradores)
    db.commit()
    print(f"✅ {len(colaboradores)} colaboradores criados!\n")
    return colaboradores

def popular_historico_salarios(db, colaboradores):
    """Popula histórico de salários"""
    print("💰 Populando Histórico de Salários...")
    
    historicos = [
        HistoricoSalario(
            colaborador_id=colaboradores[0].id,
            salario_anterior=9500.00,
            salario_novo=10500.00,
            motivo="Promoção para Sênior",
            usuario_alteracao="admin",
            data_vigencia=datetime.utcnow() - timedelta(days=180)
        ),
        HistoricoSalario(
            colaborador_id=colaboradores[1].id,
            salario_anterior=5500.00,
            salario_novo=6500.00,
            motivo="Aumento por Desempenho",
            usuario_alteracao="admin",
            data_vigencia=datetime.utcnow() - timedelta(days=90)
        ),
        HistoricoSalario(
            colaborador_id=colaboradores[4].id,
            salario_anterior=8000.00,
            salario_novo=8500.00,
            motivo="Reposição Inflacionária",
            usuario_alteracao="admin",
            data_vigencia=datetime.utcnow() - timedelta(days=60)
        ),
    ]
    
    db.add_all(historicos)
    db.commit()
    print(f"✅ {len(historicos)} registros de histórico salarial criados!\n")

def popular_historico_cargos(db, colaboradores, cargos):
    """Popula histórico de cargos"""
    print("📋 Populando Histórico de Cargos...")
    
    historicos = [
        HistoricoCargo(
            colaborador_id=colaboradores[0].id,
            cargo_anterior_id=cargos[1].id,
            cargo_novo_id=cargos[0].id,
            data_inicio=datetime.utcnow() - timedelta(days=180),
            motivo="Promoção por Desempenho",
            usuario_alteracao="admin"
        ),
        HistoricoCargo(
            colaborador_id=colaboradores[2].id,
            cargo_anterior_id=None,
            cargo_novo_id=cargos[2].id,
            data_inicio=datetime.utcnow() - timedelta(days=180),
            motivo="Admissão",
            usuario_alteracao="admin"
        ),
    ]
    
    db.add_all(historicos)
    db.commit()
    print(f"✅ {len(historicos)} registros de histórico de cargos criados!\n")

def popular_carreiras(db, colaboradores):
    """Popula histórico de carreiras"""
    print("🎯 Populando Histórico de Carreiras...")
    
    carreiras = [
        Carreira(
            colaborador_id=colaboradores[0].id,
            tipo_movimentacao=TipoMovimentacaoEnum.admissao,
            data_inicio=datetime.utcnow() - timedelta(days=1825),
            descricao="Admissão como Desenvolvedor Pleno",
            notas="Contratado via processo seletivo"
        ),
        Carreira(
            colaborador_id=colaboradores[0].id,
            tipo_movimentacao=TipoMovimentacaoEnum.promocao,
            data_inicio=datetime.utcnow() - timedelta(days=180),
            descricao="Promoção para Desenvolvedor Sênior",
            notas="Reconhecimento por excelente desempenho"
        ),
        Carreira(
            colaborador_id=colaboradores[1].id,
            tipo_movimentacao=TipoMovimentacaoEnum.admissao,
            data_inicio=datetime.utcnow() - timedelta(days=730),
            descricao="Admissão como Desenvolvedor Pleno",
            notas="Transferência interna"
        ),
        Carreira(
            colaborador_id=colaboradores[7].id,
            tipo_movimentacao=TipoMovimentacaoEnum.afastamento,
            data_inicio=datetime.utcnow() - timedelta(days=60),
            data_saida=datetime.utcnow(),
            descricao="Afastamento por Licença Médica",
            notas="Retorno previsto para próximo mês"
        ),
    ]
    
    db.add_all(carreiras)
    db.commit()
    print(f"✅ {len(carreiras)} registros de carreira criados!\n")
