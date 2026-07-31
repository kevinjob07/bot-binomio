import time
import requests

TOKEN_TELEGRAM = "8890525362:AAGRnO6kOn2cSHvn_1Sn3XndutL49-7yj5k"
CHAT_ID_TELEGRAM = "6916179759"

ACTIVOS = {
    "Crypto IDX / BTC": "https://api.binance.com/api/v3/klines?symbol=BTCUSDT&interval=1m&limit=30",
    "Solana (OTC) / SOL": "https://api.binance.com/api/v3/klines?symbol=SOLUSDT&interval=1m&limit=30",
    "EUR/USD": "https://min-api.cryptocompare.com/data/v2/histo/minute?fsym=EUR&tsym=USD&limit=30",
    "GBP/USD": "https://min-api.cryptocompare.com/data/v2/histo/minute?fsym=GBP&tsym=USD&limit=30"
}

def enviar_telegram(mensaje):
    url = f"https://api.telegram.org/bot{TOKEN_TELEGRAM}/sendMessage"
    payload = {"chat_id": CHAT_ID_TELEGRAM, "text": mensaje, "parse_mode": "HTML"}
    try:
        requests.post(url, data=payload, timeout=10)
    except Exception as e:
        print(f"Error Telegram: {e}")

def calcular_rsi(precios, periodo=14):
    ganancias, perdidas = 0, 0
    for i in range(1, periodo + 1):
        diferencia = precios[-i] - precios[-i - 1]
        if diferencia >= 0:
            ganancias += diferencia
        else:
            perdidas += abs(diferencia)
    
    if perdidas == 0:
        return 100
    rs = (ganancias / periodo) / (perdidas / periodo)
    return 100 - (100 / (1 + rs))

def analizar_activo(nombre, url):
    try:
        res = requests.get(url, timeout=8).json()
        
        if "binance" in url:
            precios = [float(candle[4]) for candle in res]
        else:
            precios = [float(candle['close']) for candle in res['Data']['Data']]
        
        if len(precios) < 25:
            return

        rsi = calcular_rsi(precios)
        sma9 = sum(precios[-9:]) / 9
        sma21 = sum(precios[-21:]) / 21
        sma9_prev = sum(precios[-10:-1]) / 9
        sma21_prev = sum(precios[-22:-1]) / 21

        # Señal COMPRA
        if sma9_prev <= sma21_prev and sma9 > sma21 and rsi < 70:
            msg = f"🚨 <b>¡SEÑAL DE COMPRA!</b> 🟢\n\n📊 <b>Activo:</b> {nombre}\n⏱️ <b>Expiración:</b> 1 Minuto\n➡️ <b>Acción:</b> <b>SUBE / CALL</b>\n\n📈 <i>RSI: {rsi:.1f} | Cruce Alcista</i>"
            enviar_telegram(msg)
            print(f"[{time.strftime('%H:%M:%S')}] COMPRA: {nombre}")

        # Señal VENTA
        elif sma9_prev >= sma21_prev and sma9 < sma21 and rsi > 30:
            msg = f"🚨 <b>¡SEÑAL DE VENTA!</b> 🔴\n\n📊 <b>Activo:</b> {nombre}\n⏱️ <b>Expiración:</b> 1 Minuto\n➡️ <b>Acción:</b> <b>BAJA / PUT</b>\n\n📉 <i>RSI: {rsi:.1f} | Cruce Bajista</i>"
            enviar_telegram(msg)
            print(f"[{time.strftime('%H:%M:%S')}] VENTA: {nombre}")

    except Exception as e:
        print(f"Error procesando {nombre}: {e}")

def ejecutar_bot():
    print("🤖 Bot Cloud Activo en Render...")
    enviar_telegram("🚀 <b>BOT BINOMO ACTIVADO (Render Cloud)</b>\nAnalizando mercado sin bloqueos...")
    
    while True:
        for nombre, url in ACTIVOS.items():
            analizar_activo(nombre, url)
            time.sleep(1)
        time.sleep(10)

if __name__ == "__main__":
    ejecutar_bot()
