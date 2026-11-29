"""Abre el dashboard con un navegador real y lo despierta si Streamlit lo ha dormido.

Streamlit Community Cloud apaga las apps tras ~12 h sin visitas. Un curl no cuenta
como visita (la app va por websocket), así que hace falta un navegador.
Sale con código 1 si la app no llega a cargar, para que el Action lo marque en rojo.
"""
import sys

from playwright.sync_api import TimeoutError as PWTimeout
from playwright.sync_api import sync_playwright

URL = "https://matriculaciones-dgt.streamlit.app"

with sync_playwright() as p:
    navegador = p.chromium.launch()
    pagina = navegador.new_page()
    pagina.goto(URL, wait_until="domcontentloaded", timeout=60_000)

    boton = pagina.get_by_test_id("wakeup-button-viewer")
    try:
        boton.wait_for(state="visible", timeout=15_000)
        print("Dormida: pulsando el botón para despertarla")
        boton.click()
    except PWTimeout:
        print("Estaba despierta")

    # La app real se carga en un iframe; esperamos a que Streamlit pinte algo dentro.
    app = pagina.frame_locator("iframe[title='streamlitApp']")
    try:
        app.locator("[data-testid='stApp']").wait_for(timeout=240_000)
        app.locator("[data-testid='stMain']").wait_for(timeout=120_000)
        pagina.wait_for_timeout(10_000)  # mantener la sesión abierta un poco
        print("App cargada")
    except PWTimeout:
        print("La app no terminó de cargar")
        navegador.close()
        sys.exit(1)

    navegador.close()
