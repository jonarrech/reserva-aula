# ReservaAula

Página web para reservar salas, laboratorios y auditorios de una institución educativa. La hice para la actividad ACA de la materia Ingeniería Web, en Ingeniería de Sistemas (CUN).

La idea es que nadie pueda reservar un espacio que ya está ocupado en ese horario.

- Página publicada: https://reserva-aula-5b069.web.app

En Firebase solo está la interfaz. La API y la base de datos corren en mi computador, por eso los datos no cargan si se abre desde otro equipo.

## Qué usé

- **Interfaz:** React y Bootstrap
- **API:** Python con FastAPI
- **Base de datos:** MySQL, con XAMPP
- **Nube:** Firebase Hosting, en el plan gratuito
- **Pruebas:** PyTest, Postman y Playwright

## Cómo ejecutarlo

Se necesita Python 3.10 o superior y tener MySQL encendido.

```
py -m pip install -r backend/requirements.txt
py iniciar.py
```

Luego se abre http://localhost:8000. La base de datos `reservaaula` se crea sola la primera vez.

Si MySQL tiene contraseña o usa otro puerto, hay que copiar `backend/.env.example` con el nombre `backend/.env` y cambiar los datos ahí. A mí me pasó: tenía dos MySQL encendidos y el de XAMPP estaba en el puerto 3307, no en el 3306.

Usuarios para probar:

| Rol | Correo | Contraseña |
| --- | --- | --- |
| Administrador | admin@reservaaula.test | Admin123* |
| Estudiante | estudiante@reservaaula.test | Estudiante123* |

El estudiante maneja sus propias reservas. El administrador ve todas las reservas y también puede crear, editar y eliminar espacios.

## Rutas de la API

Con la aplicación encendida se pueden ver y probar en http://localhost:8000/api/docs

| Método | Ruta | Para qué sirve |
| --- | --- | --- |
| GET | /api/salud | Ver si la API y la base de datos responden |
| GET | /api/resumen | Datos de la página de inicio |
| POST | /api/auth/login | Iniciar sesión |
| GET | /api/espacios | Listar los espacios |
| GET | /api/espacios/{id} | Ver un espacio y sus horarios ocupados |
| POST | /api/espacios | Crear un espacio (administrador) |
| PUT | /api/espacios/{id} | Editar un espacio (administrador) |
| DELETE | /api/espacios/{id} | Eliminar un espacio (administrador) |
| GET | /api/reservas | Listar las reservas |
| GET | /api/reservas/{id} | Ver una reserva |
| POST | /api/reservas | Crear una reserva |
| PUT | /api/reservas/{id} | Editar una reserva |
| DELETE | /api/reservas/{id} | Eliminar una reserva |

## Pruebas

PyTest (usa otra base de datos, no borra las reservas):

```
cd backend
py -m pytest -v
```

Postman: importar el archivo `pruebas/ReservaAula.postman_collection.json` y ejecutar toda la colección con la aplicación encendida.

Interfaz, también con la aplicación encendida:

```
py -m pip install playwright
py -m playwright install chromium
py pruebas/prueba_interfaz.py
```

## Carpetas

- `backend`: API, script de la base de datos y pruebas
- `frontend`: interfaz en React (`dist` es la versión compilada)
- `pruebas`: colección de Postman y pruebas de la interfaz
- `docs/img`: diagramas y capturas
