import sys
import os

# Agregar subcarpeta app al path
sys.path.append(os.path.join(os.path.dirname(__file__), "app"))

# Importar módulo db dentro del namespace de app
import app.db as db
