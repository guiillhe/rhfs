import pandas as pd
import numpy as np
from datetime import datetime
from typing import Dict, List, Tuple

class HeadcountService:
    """Serviço de análise de headcount"""
    
    def __init__(self):
        self.df = None
        self.metricas_cache = None
    
    def carregar_arquivo(self, filepath: str) -> Tuple[bool, str, int]:
        """Carrega e processa arquivo Excel"""
        try:
            # Ler abas relevantes
            self.df = pd.read_excel(filepath, sheet_name='ativos')
            self.df.columns = self.df.columns.str.lower().str.strip()
            
            # Limpeza
            self._limpar_dados()
            
            # Processamento
            self._processar_dados()
            
            return True, "Arquivo carregado com sucesso", len(self.df)
        
        except Exception as e:
            return False, str(e), 0
    
    def _limpar_dados(self):
        """Limpa dados inconsistentes"""
        for col in self.df.select_dtypes(include='object').columns:
            self.df[col] = self.df[col].astype(str).str.strip()
        
        self.df = self.df[self.df['diretoria'].notna()]
        self.df = self.df[(self.df['diretoria'] != '') & (self.df['diretoria'] != 'nan')]
    
    def _processar_dados(self):
        """Processa dados para análise"""
        # Converter data
        self.df['admissao'] = self.df['admissao'].replace('', np.nan)
        self.df['admissao'] = pd.to_datetime(self.df['admissao'], errors='coerce')
        
        # Status
        self.df['status'] = np.where(
            self.df['colaborador'].str.contains('VAGA|REPOSIÇÃO', case=False, na=False),
            'vaga',
            'ativo'
        )
        
        # Tempo de empresa
        hoje = datetime.now()
        self.df['anos_empresa'] = np.where(
            self.df['admissao'].notna(),
            ((hoje - self.df['admissao']).dt.days / 365.25).round(2),
            np.nan
        )
        
        # Senioridade
        self.df['senioridade'] = pd.cut(
            self.df['anos_empresa'],
            bins=[0, 1, 3, 5, 15, np.inf],
            labels=['0-1 ano', '1-3 anos', '3-5 anos', '5-15 anos', '15+ anos']
        )
    
    def get_metricas(self, filtro_diretoria=None, filtro_setor=None) -> Dict:
        """Calcula métricas-chave"""
        df_filtro = self._aplicar_filtros(filtro_diretoria, filtro_setor)
        
        df_ativos = df_filtro[df_filtro['status'] == 'ativo']
        df_com_data = df_ativos[df_ativos['admissao'].notna()]
        
        return {
            'headcount_total': len(df_filtro),
            'colaboradores_ativos': len(df_ativos),
            'vagas_abertas': len(df_filtro[df_filtro['status'] == 'vaga']),
            'taxa_ocupacao': (len(df_ativos) / len(df_filtro) * 100) if len(df_filtro) > 0 else 0,
            'tempo_medio_empresa': float(df_com_data['anos_empresa'].mean()) if len(df_com_data) > 0 else 0,
            'diretorias': int(df_filtro['diretoria'].nunique()),
            'setores': int(df_filtro['setor'].nunique()),
            'cargos': int(df_filtro['cargo'].nunique())
        }
    
    def get_grafico_diretoria(self, filtro_diretoria=None, filtro_setor=None) -> List[Dict]:
        """Dados para gráfico por diretoria"""
        df_filtro = self._aplicar_filtros(filtro_diretoria, filtro_setor)
        df_ativos = df_filtro[df_filtro['status'] == 'ativo']
        
        dados = df_ativos.groupby('diretoria').size().sort_values(ascending=False)
        
        return [
            {'diretoria': dir, 'quantidade': int(qtd)}
            for dir, qtd in dados.items()
        ]
    
    def get_grafico_status(self, filtro_diretoria=None, filtro_setor=None) -> List[Dict]:
        """Dados para gráfico de status"""
        df_filtro = self._aplicar_filtros(filtro_diretoria, filtro_setor)
        
        return [
            {
                'status': 'Colaboradores Ativos',
                'quantidade': int(len(df_filtro[df_filtro['status'] == 'ativo'])),
                'percentual': round(len(df_filtro[df_filtro['status'] == 'ativo']) / len(df_filtro) * 100, 1) if len(df_filtro) > 0 else 0
            },
            {
                'status': 'Vagas Abertas',
                'quantidade': int(len(df_filtro[df_filtro['status'] == 'vaga'])),
                'percentual': round(len(df_filtro[df_filtro['status'] == 'vaga']) / len(df_filtro) * 100, 1) if len(df_filtro) > 0 else 0
            }
        ]
    
    def get_top_cargos(self, limite=10, filtro_diretoria=None, filtro_setor=None) -> List[Dict]:
        """Top cargos com mais colaboradores"""
        df_filtro = self._aplicar_filtros(filtro_diretoria, filtro_setor)
        df_ativos = df_filtro[df_filtro['status'] == 'ativo']
        
        dados = df_ativos['cargo'].value_counts().head(limite)
        
        return [
            {'cargo': cargo, 'quantidade': int(qtd)}
            for cargo, qtd in dados.items()
        ]
    
    def get_senioridade(self, filtro_diretoria=None, filtro_setor=None) -> List[Dict]:
        """Distribuição por senioridade"""
        df_filtro = self._aplicar_filtros(filtro_diretoria, filtro_setor)
        df_ativos = df_filtro[df_filtro['status'] == 'ativo']
        
        dados = df_ativos[df_ativos['senioridade'].notna()]['senioridade'].value_counts().sort_index()
        total = len(df_ativos)
        
        return [
            {
                'senioridade': str(sen),
                'quantidade': int(qtd),
                'percentual': round(qtd / total * 100, 1) if total > 0 else 0
            }
            for sen, qtd in dados.items()
        ]
    
    def get_colaboradores(self, filtro_diretoria=None, filtro_setor=None, 
                         filtro_status=None, pagina=1, por_pagina=50) -> Dict:
        """Lista colaboradores com paginação"""
        df_filtro = self._aplicar_filtros(filtro_diretoria, filtro_setor, filtro_status)
        
        total = len(df_filtro)
        inicio = (pagina - 1) * por_pagina
        fim = inicio + por_pagina
        
        df_pagina = df_filtro.iloc[inicio:fim]
        
        colaboradores = df_pagina.to_dict(orient='records')
        
        return {
            'data': colaboradores,
            'total': total,
            'pagina': pagina,
            'por_pagina': por_pagina,
            'total_paginas': (total + por_pagina - 1) // por_pagina
        }
    
    def get_opcoes_filtro(self) -> Dict:
        """Retorna opções de filtros"""
        return {
            'diretorias': sorted(self.df['diretoria'].unique().tolist()),
            'setores': sorted(self.df['setor'].unique().tolist()),
            'status': self.df['status'].unique().tolist()
        }
    
    def _aplicar_filtros(self, filtro_diretoria=None, filtro_setor=None, 
                        filtro_status=None) -> pd.DataFrame:
        """Aplica filtros ao dataframe"""
        df = self.df.copy()
        
        if filtro_diretoria:
            df = df[df['diretoria'] == filtro_diretoria]
        
        if filtro_setor:
            df = df[df['setor'] == filtro_setor]
        
        if filtro_status:
            if isinstance(filtro_status, str):
                filtro_status = [filtro_status]
            df = df[df['status'].isin(filtro_status)]
        
        return df
    
    def exportar_excel(self, filtro_diretoria=None, filtro_setor=None) -> bytes:
        """Exporta dados em Excel"""
        df_filtro = self._aplicar_filtros(filtro_diretoria, filtro_setor)
        
        # Selecionar colunas relevantes
        colunas = ['colaborador', 'diretoria', 'setor', 'cargo', 'admissao', 'anos_empresa', 'status']
        df_export = df_filtro[colunas].copy()
        
        # Criar buffer
        from io import BytesIO
        buffer = BytesIO()
        
        with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
            df_export.to_excel(writer, sheet_name='Headcount', index=False)
        
        buffer.seek(0)
        return buffer.getvalue()