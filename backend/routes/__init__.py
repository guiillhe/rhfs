import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from routes.filiais import filiais_bp
from routes.diretorias import diretorias_bp
from routes.setores import setores_bp
from routes.cargos import cargos_bp
from routes.colaboradores import colaboradores_bp
from routes.historico_salario import historico_salario_bp

__all__ = ['filiais_bp', 'diretorias_bp', 'setores_bp', 'cargos_bp', 'colaboradores_bp', 'historico_salario_bp']