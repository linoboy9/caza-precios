import os
import requests

# Credenciales inyectadas de forma segura por GitHub Actions
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
AMADEUS_CLIENT_ID = os.getenv("AMADEUS_CLIENT_ID")
AMADEUS_CLIENT_SECRET = os.getenv("AMADEUS_CLIENT_SECRET")

def enviar_alerta(mensaje):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": mensaje,
        "parse_mode": "Markdown"
    }
    requests.post(url, json=payload)

def obtener_token_amadeus():
    url = "https://test.api.amadeus.com/v1/security/oauth2/token"
    headers = {"Content-Type": "application/x-www-form-urlencoded"}
    data = {
        "grant_type": "client_credentials",
        "client_id": AMADEUS_CLIENT_ID,
        "client_secret": AMADEUS_CLIENT_SECRET
    }
    response = requests.post(url, headers=headers, data=data)
    if response.status_code == 200:
        return response.json().get("access_token")
    return None

def buscar_vuelos():
    token = obtener_token_amadeus()
    if not token:
        print("Error de autenticación con la API de vuelos")
        return

    # Matriz personalizable de aeropuertos de salida y destino
    origenes = ["CCS", "BOG"]
    destinos = ["MAD", "BCN"]
    
    # Precio máximo aceptable (Umbral de ganga / Error Fare)
    umbral_precio = 500  

    headers = {"Authorization": f"Bearer {token}"}
    
    for origen in origenes:
        for destino in destinos:
            url = f"https://test.api.amadeus.com/v2/shopping/flight-offers?originLocationCode={origen}&destinationLocationCode={destino}&departureDate=2026-10-01&adults=1&max=5"
            response = requests.get(url, headers=headers)
            
            if response.status_code == 200:
                ofertas = response.json().get("data", [])
                for oferta in ofertas:
                    precio = float(oferta["price"]["total"])
                    moneda = oferta["price"]["currency"]
                    
                    if precio <= umbral_precio:
                        mensaje = f"🚨 *¡Alerta de Vuelo Barato!* 🚨\n\n Ruta: {origen} ➡️ {destino}\n Precio: {precio} {moneda}\n Umbral superado: Menor o igual a ${umbral_precio}"
                        enviar_alerta(mensaje)

if __name__ == "__main__":
    buscar_vuelos()
