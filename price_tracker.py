import requests
from bs4 import BeautifulSoup
import re

# --- CONFIGURACIÓN DE TELEGRAM ---
TELEGRAM_BOT_TOKEN = "7664029918:AAEmKjkI5IOPAhCfI4NQbeq17lzaKe6fPME"
TELEGRAM_CHAT_ID = "8195096199"

# --- CONFIGURACIÓN DEL OBJETIVO ---
URL = "https://ejemplo.com/producto-a-vigilar"
THRESHOLD_PRICE = 50.00  # Alerta si baja de este monto

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept-Language": "es-ES,es;q=0.9,en;q=0.5",
}

def send_telegram_alert(message):
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {"chat_id": TELEGRAM_CHAT_ID, "text": message}
    try:
        response = requests.post(url, json=payload, timeout=5)
        if response.status_code == 200:
            print("📲 ¡Alerta enviada con éxito a tu Telegram!")
        else:
            print(f"⚠️ Error al enviar alerta: {response.text}")
    except Exception as e:
        print(f"❌ Error de conexión con Telegram: {e}")

def check_price():
    try:
        print(f"🔍 Analizando el sitio: {URL}")
        response = requests.get(URL, headers=HEADERS, timeout=15)
        
        if response.status_code != 200:
            print(f"⚠️ El servidor respondió con código: {response.status_code}")
            return

        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Cambia este selector por la clase o ID real del precio de la tienda que elijas
        price_element = soup.select_one(".product-price-value")
        
        if not price_element:
            print("❌ No se encontró el elemento del precio. Revisa el selector CSS.")
            return

        price_text = price_element.get_text()
        clean_price_str = re.sub(r'[^\d.]', '', price_text.replace(',', ''))
        current_price = float(clean_price_str)

        print(f"💰 Precio actual detectado: ${current_price}")

        if current_price <= THRESHOLD_PRICE:
            alert_msg = f"🚨 ¡OFERTA O GLITCH DETECTADO! El precio bajó a ${current_price}. Enlace: {URL}"
            send_telegram_alert(alert_msg)
        else:
            print("✔️ Precio estable o por encima del límite.")

    except Exception as e:
        print(f"❌ Error durante el scraping: {e}")

if __name__ == "__main__":
    check_price()
