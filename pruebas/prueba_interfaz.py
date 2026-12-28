"""Pruebas funcionales de interfaz con Playwright.

Uso:  pip install playwright && playwright install chromium
      python pruebas/prueba_interfaz.py [URL] [carpeta de capturas]
Claves distintas a las de desarrollo: variables ADMIN_PASSWORD y ESTUDIANTE_PASSWORD.
"""
import os
import re
import sys
import time
from datetime import date, timedelta
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

URL = (sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000").rstrip("/")
CAPTURAS = Path(sys.argv[2] if len(sys.argv) > 2 else "capturas")
CAPTURAS.mkdir(parents=True, exist_ok=True)
FECHA = (date.today() + timedelta(days=5)).isoformat()
MOTIVO = f"Tutoría de Ingeniería Web {int(time.time()) % 10000}"
resultados = []


def caso(nombre, funcion):
    try:
        funcion()
        resultados.append(True)
        print(f"  OK     {nombre}")
    except Exception as error:
        resultados.append(False)
        print(f"  FALLO  {nombre}\n{error}")


with sync_playwright() as p:
    navegador = p.chromium.launch(executable_path=os.environ.get("CHROME"))
    pagina = navegador.new_page(viewport={"width": 1280, "height": 720}, locale="es-CO", timezone_id="America/Bogota")
    pagina.set_default_timeout(8000)
    expect.set_options(timeout=8000)
    pagina.on("dialog", lambda d: d.accept())
    foto = lambda nombre: pagina.screenshot(path=CAPTURAS / f"{nombre}.png")

    def ingresar(correo, clave):
        pagina.goto(f"{URL}/ingresar")
        pagina.get_by_label("Correo").fill(correo)
        pagina.get_by_label("Contraseña").fill(clave)
        pagina.get_by_role("main").get_by_role("button", name="Ingresar").click()

    def inicio_de(correo, clave):
        ingresar(correo, clave)
        expect(pagina.get_by_role("button", name="Cerrar sesión")).to_be_visible()
        pagina.get_by_role("link", name="Inicio").click()

    def protegida():
        pagina.goto(f"{URL}/reservas")
        expect(pagina).to_have_url(re.compile("/ingresar$"))

    def login_vacio():
        pagina.get_by_role("main").get_by_role("button", name="Ingresar").click()
        expect(pagina.get_by_text("Escribe un correo válido")).to_be_visible()

    def login_malo():
        ingresar("admin@reservaaula.test", "incorrecta")
        expect(pagina.get_by_role("alert")).to_have_text("Correo o contraseña incorrectos")

    def login_bueno():
        inicio_de("estudiante@reservaaula.test", os.environ.get("ESTUDIANTE_PASSWORD", "Estudiante123*"))
        expect(pagina.get_by_text("Mis próximas reservas")).to_be_visible()

    def formulario_invalido():
        pagina.get_by_role("link", name="Nueva reserva").click()
        pagina.get_by_role("button", name="Guardar reserva").click()
        expect(pagina.locator(".is-invalid")).to_have_count(6)
        foto("formulario_errores")

    def llenar(inicio, fin):
        pagina.goto(f"{URL}/reservas/nueva")
        pagina.get_by_label("Espacio").select_option(label="Sala 101 (30 personas)")
        pagina.get_by_label("Motivo").fill(MOTIVO)
        pagina.get_by_label("Fecha").fill(FECHA)
        pagina.get_by_label("Desde").fill(inicio)
        pagina.get_by_label("Hasta").fill(fin)
        pagina.get_by_label("Asistentes").fill("18")
        pagina.get_by_role("button", name="Guardar reserva").click()

    def crear():
        llenar("08:00", "10:00")
        expect(pagina.get_by_role("heading", name=MOTIVO)).to_be_visible()
        foto("reservas_escritorio")

    def cruce():
        llenar("09:00", "11:00")
        expect(pagina.get_by_role("alert")).to_have_text("El espacio ya está reservado en ese horario")
        foto("reserva_cruzada")

    def editar():
        pagina.goto(f"{URL}/reservas")
        pagina.locator("article", has_text=MOTIVO).get_by_role("link", name="Editar").click()
        pagina.get_by_label("Hasta").fill("11:30")
        pagina.get_by_role("button", name="Guardar reserva").click()
        expect(pagina.locator("article", has_text=MOTIVO)).to_contain_text("08:00 a 11:30")

    def responsivo():
        for nombre, ancho, alto in [("movil", 390, 844), ("tableta", 768, 1024), ("escritorio", 1280, 720)]:
            pagina.set_viewport_size({"width": ancho, "height": alto})
            for vista, ruta in [("inicio", "/"), ("espacios", "/espacios"), ("reservas", "/reservas"), ("formulario", "/reservas/nueva")]:
                pagina.goto(URL + ruta, wait_until="networkidle")
                desborde = pagina.evaluate("document.documentElement.scrollWidth - window.innerWidth")
                assert desborde <= 0, f"{vista} se desborda {desborde}px en {nombre}"
                foto(f"{vista}_{nombre}")

    def eliminar():
        pagina.goto(f"{URL}/reservas")
        pagina.locator("article", has_text=MOTIVO).get_by_role("button", name="Eliminar").click()
        expect(pagina.locator("article", has_text=MOTIVO)).to_have_count(0)

    def admin_espacios():
        pagina.get_by_role("button", name="Cerrar sesión").click()
        inicio_de("admin@reservaaula.test", os.environ.get("ADMIN_PASSWORD", "Admin123*"))
        expect(pagina.get_by_text("Hola, Administrador")).to_be_visible()
        pagina.goto(f"{URL}/espacios/nuevo")
        nombre = f"Sala {MOTIVO[-4:]}"
        pagina.get_by_label("Nombre").fill(nombre)
        pagina.get_by_label("Capacidad").fill("12")
        pagina.get_by_label("Ubicación").fill("Bloque D, piso 1")
        pagina.get_by_role("button", name="Guardar espacio").click()
        expect(pagina.get_by_role("heading", name=nombre)).to_be_visible()
        foto("detalle_admin")
        pagina.get_by_role("button", name="Eliminar").click()
        expect(pagina).to_have_url(f"{URL}/espacios")
        expect(pagina.get_by_role("heading", name="Sala 101")).to_be_visible()
        expect(pagina.get_by_role("heading", name=nombre)).to_have_count(0)

    print(f"Pruebas de interfaz en {URL}\n")
    caso("Una vista privada redirige al ingreso", protegida)
    caso("El ingreso valida campos vacíos", login_vacio)
    caso("El ingreso rechaza una clave incorrecta", login_malo)
    caso("El estudiante ingresa y ve su panel", login_bueno)
    caso("El formulario marca los 6 campos vacíos", formulario_invalido)
    caso("Se crea una reserva", crear)
    caso("Se avisa cuando el horario está ocupado", cruce)
    caso("Se edita una reserva", editar)
    caso("Sin desborde en móvil, tableta y escritorio", responsivo)
    caso("Se elimina una reserva", eliminar)
    caso("El administrador crea y elimina un espacio", admin_espacios)
    navegador.close()

print(f"\n{sum(resultados)} de {len(resultados)} pruebas correctas")
sys.exit(0 if all(resultados) else 1)
