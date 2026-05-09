import requests
import random
import time
import json

# URL ini akan kita dapatkan dari n8n di Langkah 3
# Untuk SEKARANG, gunakan URL Webhook "TEST" dari n8n
N8N_WEBHOOK_URL = "http://localhost:5678/webhook-test/xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx" 
# GANTI DENGAN URL TEST WEBHOOK N8N ANDA

SENSOR_ID = "MESIN-01"

def generate_data():
    """Menghasilkan data sensor palsu."""
    data = {
        "sensor_id": SENSOR_ID,
        "temperature": round(random.uniform(70.0, 95.0), 2),  # Suhu C
        "vibration": round(random.uniform(0.5, 3.0), 2)      # Vibrasi (mm/s)
    }
    
    # Tambahkan anomali sesekali
    if random.randint(1, 100) > 95:
        print("!!! ANOMALI TERDETEKSI !!!")
        data["temperature"] = round(random.uniform(110.0, 120.0), 2)
        
    return data

def send_data(data):
    """Mengirim data ke webhook n8n."""
    try:
        headers = {'Content-Type': 'application/json'}
        response = requests.post(N8N_WEBHOOK_URL, data=json.dumps(data), headers=headers, timeout=5)
        
        if response.status_code == 200:
            print(f"[{time.ctime()}] Data terkirim: {data}")
        else:
            print(f"Gagal mengirim data. Status: {response.status_code}")
            print(f"Response: {response.text}")
            
    except requests.exceptions.RequestException as e:
        print(f"Error koneksi: {e}")

if __name__ == "__main__":
    print(f"Memulai simulasi sensor untuk {SENSOR_ID}. Mengirim data ke {N8N_WEBHOOK_URL}")
    print("Tekan Ctrl+C untuk berhenti.")
    
    while True:
        sensor_data = generate_data()
        send_data(sensor_data)
        time.sleep(5) # Kirim data setiap 5 detik