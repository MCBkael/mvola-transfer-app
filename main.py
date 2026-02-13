import requests
import time
import json
import secrets
import base64
from datetime import datetime, timedelta
from flask import Flask, request, jsonify

app = Flask(__name__)

# --- CONFIG ---
MVOLA_KEY = 'ta_clé_mvola'  # Remplace par ta vraie clé
ALIPAY_ID = 'ton_id_alipay'  # Remplace par ton ID
EXCHANGES = ['binance', 'transak', 'moonpay']

active_tokens = {}  # Tokens en mémoire (éphémère)

@app.route('/generate_token', methods=['POST'])
def generate_token_route():
    data = request.json
    mvola_number = data.get('mvola_number')
    if not mvola_number:
        return jsonify({"error": "Numéro MVola requis"}), 400
    token = base64.urlsafe_b64encode(secrets.token_hex(16).encode()).decode()
    active_tokens[token] = (mvola_number, datetime.now() + timedelta(hours=24))
    return jsonify({"token": token, "link": f"https://{request.host}/transfer?token={token}"})

def get_best_route(amount):
    routes = []
    for ex in EXCHANGES:
        try:
            # API réelle à adapter ; ici exemple fictif
            rate = requests.get(f'https://api.{ex}.com/rate/MGA-USDT').json().get('rate', 0.0002)
            fee = 0.005 * amount / rate
            delay = 120 if ex == 'binance' else 60
            routes.append((rate, fee, delay, ex))
        except:
            continue
    if not routes: return None
    return min(routes, key=lambda x: x[1] + x[2] * 0.01)

@app.route('/transfer', methods=['POST'])
def handle_transfer_route():
    data = request.json
    token = data.get('token')
    amount = data.get('amount')
    if not token or not amount:
        return jsonify({"error": "Token et montant requis"}), 400
    now = datetime.now()
    if token not in active_tokens:
        return jsonify({"error": "Lien invalide ou expiré."}), 400
    mvola_num, exp = active_tokens[token]
    if now > exp:
        del active_tokens[token]
        return jsonify({"error": "Lien expiré."}), 400
    
    best = get_best_route(amount)
    if not best:
        return jsonify({"error": "Pas de route disponible."}), 400
    
    # Appels API réels (adapte avec tes endpoints)
    # Ex: requests.post('https://api.mvola.mg/transfer', data={'amount': amount, 'key': MVOLA_KEY})
    # Ex: requests.post('https://api.alipay.com/receive', data={'amount': amount / best[0] - best[1], 'id': ALIPAY_ID})
    
    del active_tokens[token]
    return jsonify({"message": "Transfert envoyé.", "route": best[3], "frais": best[1], "temps": best[2]})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))
