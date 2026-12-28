"""Enciende ReservaAula:  python iniciar.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "backend"))

try:
    import pymysql
    import uvicorn
    from app import config, db
except ModuleNotFoundError as error:
    sys.exit(f"Falta instalar {error.name}. Ejecuta:  python -m pip install -r backend/requirements.txt")

if __name__ == "__main__":
    try:
        db.preparar()
    except pymysql.err.OperationalError as error:
        if error.args[0] == 1045:
            sys.exit("MySQL rechazó el usuario o la contraseña. Escríbelos en backend/.env (copia .env.example).")
        sys.exit(f"No hay conexión con MySQL en {config.DB_HOST}:{config.DB_PORT}. "
                 "Enciéndelo en XAMPP o revisa el servicio de MySQL.")
    print("\nReservaAula lista en http://localhost:8000   (Ctrl + C para apagar)\n")
    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, log_level="warning")
