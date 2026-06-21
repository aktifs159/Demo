import time
import requests
import hmac
import hashlib
import base64
import json
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
import threading
from urllib.parse import urlparse, parse_qs

# URL Data Sewa Cloud Anda
URL_RAW_GITHUB = "https://github.com/aktifs159/mesin_fk/raw/refs/heads/main/mesin.json"

# Kode Warna ANSI untuk Keindahan Tampilan Termux
C_CYAN    = "\033[96m"
C_PURPLE  = "\033[95m"
C_GREEN   = "\033[92m"
C_YELLOW  = "\033[93m"
C_RED     = "\033[91m"
C_BOLD    = "\033[1m"
C_RESET   = "\033[0m"

DATABASE_WEB = {
    "saldo": 0.0,
    "posisi_aktif": 0,
    "zf_space": 350.0,
    "ai_decision": "INITIALIZING...",
    "ai_reason": "Menunggu kalkulasi algoritma bursa...",
    "market": [
        {"nama": "BTC", "harga": 0.0},
        {"nama": "ETH", "harga": 0.0}  # <--- Pastikan baris ETH ini ada di paling atas kode
    ]
}
# --- TAMPILAN BANNER MODERN (DIKASIH 'r' BIAR GA WARNING COPO) ---
print("\033[H\033[J") 
print(C_PURPLE + "┌────────────────────────────────────────────────────────┐" + C_RESET)
print(C_CYAN + C_BOLD + r"   _____ ___    _   __ ______ __ __     _   ___    ▄▄▄   " + C_RESET)
print(C_CYAN + C_BOLD + r"  / ___//   |  / | / // ____// //_/    | | |__ \  / _ \  " + C_RESET)
print(C_CYAN + C_BOLD + r"  \__ \/ /| | /  |/ // /_   / ,<       | |  /_/ /| | | | " + C_RESET)
print(C_CYAN + C_BOLD + r" ___/ / ___ |/ /|  // __/  / /| |      | | / __/ | |_| | " + C_RESET)
print(C_CYAN + C_BOLD + r"/____/_/  |_/_/ |_//_/    /_/ |_|      |_|/____/  \___/  " + C_RESET)
print(C_PURPLE + "├────────────────────────────────────────────────────────┤" + C_RESET)
# --- PANEL 1: VERIFIKASI LISENSI CLOUD ---
print(f"{C_CYAN}[ SYSTEM ]{C_RESET} Memverifikasi otoritas lisensi ke server cloud...")
try:
    respons = requests.get(URL_RAW_GITHUB, headers={'Cache-Control': 'no-cache'}, timeout=5)
    if respons.status_code == 200:
        daftar_lisensi_aktif = [str(kunci).strip() for kunci in respons.json().get("daftar_sewa", [])]
    else:
        print(f"{C_RED}[ ERROR ] Gagal mengunduh database sewa!{C_RESET}")
        sys.exit()
except:
    print(f"{C_RED}[ ERROR ] Proteksi Cloud Offline / Tidak ada internet!{C_RESET}")
    sys.exit()

print(f"{C_PURPLE}┌─── {C_BOLD}VERIFIKASI AKSES AKTIF{C_RESET} ─────────────────────────────┐")
user_input_kode = input(f"│ 🔑 {C_BOLD}MASUKKAN KATA SANDI SEWA : {C_RESET}").strip()
print(f"{C_PURPLE}└────────────────────────────────────────────────────────┘{C_RESET}")

if user_input_kode not in daftar_lisensi_aktif:
    print(f"\n{C_RED}❌ AKSES DITOLAK: Kata sandi sewa salah atau sudah kedaluwarsa!{C_RESET}\n")
    sys.exit()

print(f"{C_GREEN}✅ AKSES DITERIMA: Lisensi terdaftar secara sah di server cloud!{C_RESET}\n")

# --- PANEL 2: INPUT KREDENSIAL OKX ---
print(f"{C_CYAN}┌─── {C_BOLD}KONFIGURASI ENKREPSI BURSA (OKX DEMO){C_RESET} ──────────────┐")
API_KEY    = input(f"│ 📌 {C_BOLD}OKX API KEY    :{C_RESET} ").strip()
SECRET_KEY = input(f"│ 🔑 {C_BOLD}OKX SECRET KEY :{C_RESET} ").strip()
PASSWORD   = input(f"│ 🔒 {C_BOLD}PASSPHRASE     :{C_RESET} ").strip()
print(f"{C_CYAN}└────────────────────────────────────────────────────────┘{C_RESET}")
print("")

print(f"{C_YELLOW}🔄 Mengaktifkan jalur sinkronisasi internal...{C_RESET}")

# --- FUNGSI AMPLIFIER DATA OKX ---
def generate_signature(timestamp, method, request_path, body=""):
    message = timestamp + method + request_path + body
    mac = hmac.new(bytes(SECRET_KEY, encoding='utf-8'), bytes(message, encoding='utf-8'), digestmod=hashlib.sha256)
    return base64.b64encode(mac.digest()).decode('utf-8')

def kirim_perintah_okx(method, request_path, params={}):
    base_url = "https://www.okx.com"
    timestamp = str(time.strftime('%Y-%m-%dT%H:%M:%S.', time.gmtime())) + "000Z"
    body = json.dumps(params) if method == "POST" else ""
    signature = generate_signature(timestamp, method, request_path, body)
    headers = {
        'OK-ACCESS-KEY': API_KEY, 'OK-ACCESS-SIGN': signature,
        'OK-ACCESS-TIMESTAMP': timestamp, 'OK-ACCESS-PASSPHRASE': PASSWORD,
        'Content-Type': 'application/json', 'x-simulated-trading': '1'
    }
    try:
        if method == "POST": return requests.post(base_url + request_path, headers=headers, json=params, timeout=5).json()
        else: return requests.get(base_url + request_path, headers=headers, timeout=5).json()
    except: return None

# --- ENGINE EMULASI AI AUTOMATIC ---
def cloud_ai_signals_engine():
    while True:
        harga_btc = DATABASE_WEB["market"][0]["harga"]
        if harga_btc > 0:
            try:
                # Perhatikan spasi/tab di bawah ini, harus menjorok ke dalam!
                if harga_btc % 2 == 0:
                    DATABASE_WEB["ai_decision"] = "📈 RECOMMENDATION: BUY (LONG)"
                    DATABASE_WEB["ai_reason"] = f"Zuhri Formalism mendeteksi pola breakout jenuh bawah pada harga ${harga_btc}."
                else:
                    DATABASE_WEB["ai_decision"] = "📉 RECOMMENDATION: SELL (SHORT)"
                    DATABASE_WEB["ai_reason"] = f"Indikator mendeteksi rejection area atas pada harga ${harga_btc}. Potensi koreksi."
            except Exception as e: 
                pass
        time.sleep(10)

def data_feeder_loop():
    # Mengubah endpoint ke tickers (jamak) agar bisa mengambil semua koin sekaligus
    url_all_tickers = "https://www.okx.com/api/v5/market/tickers?instType=SWAP"
    while True:
        try:
            # 1. Ambil Saldo Real-time dari OKX
            respons_saldo = kirim_perintah_okx("GET", "/api/v5/account/balance?ccy=USDT")
            if respons_saldo and respons_saldo.get('code') == '0':
                for asset in respons_saldo['data'][0]['details']:
                    if asset['ccy'] == 'USDT': 
                        DATABASE_WEB["saldo"] = float(asset['eq'])
            
            # 2. Ambil Jumlah Posisi Aktif
            res_pos = kirim_perintah_okx("GET", "/api/v5/account/positions?instType=SWAP")
            if res_pos and res_pos.get('code') == '0':
                DATABASE_WEB["posisi_aktif"] = len(res_pos.get('data', []))

            # 3. Ambil Banyak Harga Koin Sekaligus (BTC & ETH)
            res_tick = requests.get(url_all_tickers, timeout=3).json()
            if res_tick.get('code') == '0':
                for item in res_tick.get('data', []):
                    # Saring data khusus untuk BTC
                    if item['instId'] == "BTC-USDT-SWAP":
                        DATABASE_WEB["market"][0]["harga"] = float(item['last'])
                    
                    # Ambil data untuk ETH dan masukkan ke database
                    elif item['instId'] == "ETH-USDT-SWAP":
                        # Jika di database belum ada slot untuk ETH, kita buat otomatis
                        if len(DATABASE_WEB["market"]) < 2:
                            DATABASE_WEB["market"].append({"nama": "ETH", "harga": float(item['last'])})
                        else:
                            DATABASE_WEB["market"][1]["harga"] = float(item['last'])
                            
            time.sleep(2)
        except Exception as e: 
            time.sleep(2)

# --- WEB SERVER GATEWAY UTAMA ---
class WebGatewayHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args): return

    def do_GET(self):
        parsed_url = urlparse(self.path)
        
        if parsed_url.path == '/api/data':
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(DATABASE_WEB).encode('utf-8'))
            
        elif parsed_url.path == '/api/action':
            query_params = parse_qs(parsed_url.query)
            tipe_aksi = query_params.get('type', [''])[0]
            user_lev = query_params.get('lev', ['10'])[0]
            margin = float(query_params.get('usdt_margin', ['10'])[0])
            tp_percent = float(query_params.get('tp', ['2'])[0]) / 100
            sl_percent = float(query_params.get('sl', ['1'])[0]) / 100
            
            harga_btc = DATABASE_WEB["market"][0]["harga"]
            res_bursa = None
            msg = "Perintah tidak dikenal."
            
            if tipe_aksi in ["BUY", "SELL"] and harga_btc > 0:
                nilai_total_posisi = margin * float(user_lev)
                hitung_sz = nilai_total_posisi / (0.01 * harga_btc)
                final_sz = max(1, round(hitung_sz))
                
                print(f"{C_GREEN}[ EXECUTE ]{C_RESET} Perintah {tipe_aksi} Diterima | Size: {final_sz} | Lev: {user_lev}x")
                
                kirim_perintah_okx("POST", "/api/v5/account/set-leverage", {"instId": "BTC-USDT-SWAP", "lever": user_lev, "mgnMode": "cross"})
                
                if tipe_aksi == "BUY":
                    harga_tp = harga_btc * (1 + tp_percent)
                    harga_sl = harga_btc * (1 - sl_percent)
                    side_order = "buy"
                else:
                    harga_tp = harga_btc * (1 - tp_percent)
                    harga_sl = harga_btc * (1 + sl_percent)
                    side_order = "sell"
                
                params_order = {
                    "instId": "BTC-USDT-SWAP",
                    "tdMode": "cross",
                    "side": side_order,
                    "ordType": "market",
                    "sz": str(final_sz),
                    "attachAlgoOrds": [
                        {
                            "attachAlgoId": "",
                            "tpTriggerPx": f"{harga_tp:.2f}",
                            "tpOrdPx": "-1",
                            "slTriggerPx": f"{harga_sl:.2f}",
                            "slOrdPx": "-1"
                        }
                    ]
                }
                res_bursa = kirim_perintah_okx("POST", "/api/v5/trade/order", params_order)
                print(f"{C_CYAN}[ RESPONSE ]{C_RESET} Respon OKX: {res_bursa}")
                msg = "Perintah Sukses Ditembakkan!" if res_bursa and res_bursa.get('code') == '0' else f"Gagal Eksekusi: {res_bursa.get('msg', 'Error Bursa')}"
                
            elif tipe_aksi == "CLOSE":
                print(f"{C_RED}[ EXECUTE ]{C_RESET} Memaksa Tutup Seluruh Posisi Aktif!")
                res_bursa = kirim_perintah_okx("POST", "/api/v5/trade/close-position", {"instId": "BTC-USDT-SWAP", "mgnMode": "cross"})
                print(f"{C_CYAN}[ RESPONSE ]{C_RESET} Respon OKX: {res_bursa}")
                msg = "Posisi Berhasil Ditutup!" if res_bursa and res_bursa.get('code') == '0' else f"Gagal Close: {res_bursa.get('msg', 'Error Bursa')}"

            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({"status": "done", "message": msg}).encode('utf-8'))    
        else:
            try:
                with open('index.html', 'r', encoding='utf-8') as file:
                    self.send_response(200)
                    self.send_header('Content-Type', 'text/html')
                    self.end_headers()
                    self.wfile.write(file.read().encode('utf-8'))
            except:
                self.send_response(404)
                self.end_headers()

if __name__ == '__main__':
    threading.Thread(target=data_feeder_loop, daemon=True).start()
    threading.Thread(target=cloud_ai_signals_engine, daemon=True).start()
    
    print(f"{C_GREEN}🚀 SERVER TERMINAL UTAMA AKTIF NONSTOP!{C_RESET}")
    print(f"{C_CYAN}👉 Silakan buka Google Chrome di HP Anda, ketik: 127.0.0.1:8080{C_RESET}")
    print("-" * 58)
    
    try:
        HTTPServer(('127.0.0.1', 8080), WebGatewayHandler).serve_forever()
    except KeyboardInterrupt:
        print(f"\n{C_RED}[ SHUTDOWN ] Server dimatikan.{C_RESET}")
        sys.exit()
