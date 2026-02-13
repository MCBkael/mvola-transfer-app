import requests
import time
import json
import secrets
import base64
from datetime import datetime, timedelta

# --- CONFIG ---
MVOLA_KEY = 'ta_clé_mvola'
ALIPAY_ID = 'ton_id_alipay'
EXCHANGES = ['binance', 'transak', 'moonpay']

# Stockage éphémère des tokens
active_tokens =  # {token: (num_mvola, expiration)}

def generate_token(mvola_number):
    token = base64.urlsafe_b64encode(secrets.token_hex(16).encode()).decode()
    active_tokens = (mvola_number, datetime.now() + timedelta(hours=24))
    return token

def get_best_route(amount):
    routes = []
    for ex in EXCHANGES:
        try:
            rate = requests.get(f'https://api.{ex}.com/rate/MGA-USDT').json().get('rate', 0.0002)
            fee = 0.005 * amount / rate  # frais estimé
            delay = 120 if ex == 'binance' else 60
            routes.append((rate, fee, delay, ex))
        except Exception as e:
            print(f"{ex} down : {e}")
            continue
    if not routes: return None
    # Minimise coût + 1% du temps
    return min(routes, key=lambda x: x[1 2] * 0.01)

def handle_transfer(token, amount):
    now = datetime.now()
    if token not in active_tokens:
        return "Lien invalide ou expiré."
    mvola_num, exp = active_tokens if now > exp:
        del active_tokens return "Lien expiré."
    
    best = get_best_route(amount)
    if not best: return "Pas de route disponible."
    
    print(f" Transfert {amount} Ar → USDT → Alipay via {best[3]}")
    print(f"Frais : {best[1 2]} secondes.")
    
    # Ici : appel MVola API
    # requests.post('https://mvola.airtel.africa/send', data={'to': 'exchange', 'amount': amount, 'key': MVOLA_KEY})
    
    # Ici : appel Alipay
    # requests.post('https://api.alipay.com/transfer', data={'from': 'usdt_wallet', 'to': ALIPAY_ID, 'amount': amount / best[0 2] / 60)
    del active_tokens return "Transfert envoyé."

# --- MODE D'UTILISATION ---
if __name__ == "__main__":
    print("Mode dev : entre ton numéro MVola")
    num = input("Num MVola : ")
    token = generate_token(num)
    print(f"Voici ton lien : https://tonapp.onrender.com?token={token}")
    while True:
        t = input("Token ? ")
        m = input("Montant ? ")
        print(handle_transfer(t, float(m)))
