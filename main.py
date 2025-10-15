print("🔥 MAIN ACTIVADO:", __file__)

# main.py (alias root-level)
from app.main import app

# Este archivo permite que los tests (pytest) y gunicorn encuentren la app
# sin cambiar las rutas internas ni la estructura del proyecto.
