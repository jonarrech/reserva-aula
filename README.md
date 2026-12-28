# ReservaAula

Sitio web full-stack para reservar salas, laboratorios y auditorios. Proyecto ACA de Ingeniería Web.

| Capa | Tecnología |
| --- | --- |
| Frontend | React 19, Bootstrap 5 |
| Backend | Python, FastAPI |
| Base de datos | MySQL (XAMPP o MySQL Workbench) |
| Nube | Firebase Hosting (Google Cloud) |
| Pruebas | PyTest, Postman, Playwright |

## Ejecutar

Requisitos: Python 3.10 o superior y MySQL encendido.

```bash
python -m pip install -r backend/requirements.txt   # solo la primera vez
python iniciar.py                                    # abre http://localhost:8000
```

La base `reservaaula` se crea sola. Con XAMPP no hay que configurar nada. Si tu MySQL tiene contraseña, copia `backend/.env.example` como `backend/.env` y escríbela allí.

| Rol | Correo | Contraseña |
| --- | --- | --- |
| Administrador | admin@reservaaula.test | Admin123* |
| Estudiante | estudiante@reservaaula.test | Estudiante123* |

## API

Documentación interactiva (Swagger): http://localhost:8000/api/docs

| Método | Ruta | Acceso | Respuestas |
| --- | --- | --- | --- |
| GET | /api/salud | Público | 200 |
| GET | /api/resumen | Con sesión | 200, 401 |
| POST | /api/auth/login | Público | 200, 400, 401 |
| GET | /api/espacios | Público | 200, 400 |
| GET | /api/espacios/{id} | Público | 200, 400, 404 |
| POST | /api/espacios | Admin | 201, 400, 401, 403, 409 |
| PUT | /api/espacios/{id} | Admin | 200, 400, 401, 403, 404, 409 |
| DELETE | /api/espacios/{id} | Admin | 200, 400, 401, 403, 404, 409 |
| GET | /api/reservas | Con sesión | 200, 401 |
| GET | /api/reservas/{id} | Dueño o admin | 200, 400, 401, 403, 404 |
| POST | /api/reservas | Con sesión | 201, 400, 401, 404, 409 |
| PUT | /api/reservas/{id} | Dueño o admin | 200, 400, 401, 403, 404, 409 |
| DELETE | /api/reservas/{id} | Dueño o admin | 200, 400, 401, 403, 404 |

Un fallo no previsto responde 500 sin exponer detalles internos.

## Pruebas

- **Automatizadas:** `cd backend` y luego `python -m pytest -v`. Usan una base aparte, `reservaaula_pruebas`.
- **Postman:** importa `pruebas/ReservaAula.postman_collection.json` y usa *Run collection* con la aplicación encendida.
- **Interfaz (opcional):** `python -m pip install playwright`, `python -m playwright install chromium` y, con la aplicación encendida, `python pruebas/prueba_interfaz.py`.

## Estructura

```
iniciar.py   Enciende la aplicación
backend/     API en Python, script SQL y pruebas
frontend/    Interfaz en React (dist/ es la versión compilada)
pruebas/     Colección de Postman y pruebas de interfaz
docs/        Guía de entrega, diagramas y capturas
```

Para cambiar la interfaz se necesita Node.js 22: en `frontend`, ejecuta `npm install` y luego `npm run build`.

