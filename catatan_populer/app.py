import json
import os

# Konfigurasi Path File Simulasi
MONGO_FILE = 'database/mongodb_data.json'
REDIS_FILE = 'database/redis_data.json'

def load_data(filepath, default_type):
    """Membaca data dari file JSON simulasi."""
    if not os.path.exists(filepath):
        return default_type
    try:
        with open(filepath, 'r') as f:
            return json.load(f)
    except json.JSONDecodeError:
        return default_type

def save_data(filepath, data):
    """Menyimpan data ke file JSON simulasi."""
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, 'w') as f:
        json.dump(data, f, indent=4)

def buat_catatan():
    """Simulasi: Membuat catatan dan menyimpannya di MongoDB."""
    print("\n--- Buat Catatan Baru ---")
    judul = input("Judul Catatan : ")
    isi = input("Isi Catatan   : ")
    
    # 1. Ambil data MongoDB yang ada
    db_mongo = load_data(MONGO_FILE, [])
    
    # 2. Buat dokumen baru
    new_id = str(len(db_mongo) + 1)
    catatan_baru = {
        "id": new_id,
        "judul": judul,
        "isi": isi,
        "views": 0 # Default views 0
    }
    
    # 3. Simpan kembali ke MongoDB
    db_mongo.append(catatan_baru)
    save_data(MONGO_FILE, db_mongo)
    print(f"[SUCCESS] Catatan '{judul}' berhasil disimpan ke MongoDB.")

    # 4. Invalidate (Hapus) Cache Redis karena ada data baru
    db_redis = load_data(REDIS_FILE, {})
    if "cache:catatan_populer" in db_redis:
        db_redis["cache:catatan_populer"] = [] # Kosongkan cache
        save_data(REDIS_FILE, db_redis)

def lihat_catatan_populer():
    """Simulasi: Mengambil catatan populer, utamakan dari Redis Cache."""
    print("\n--- Catatan Populer ---")
    
    # 1. Cek Redis Cache Terlebih Dahulu
    db_redis = load_data(REDIS_FILE, {})
    cache = db_redis.get("cache:catatan_populer", [])
    
    if cache:
        # HIT CACHE! Data diambil dari memori (simulasi)
        print("[CACHE HIT] Mengambil data dari Redis (Lebih Cepat):")
        for cat in cache:
            print(f"- {cat['judul']} ({cat['views']} views)")
        return

    # 2. Jika Cache Kosong (MISS), ambil dari MongoDB
    print("[CACHE MISS] Mengambil data dari MongoDB (Proses query)...")
    db_mongo = load_data(MONGO_FILE, [])
    
    # Sorting catatan berdasarkan views terbanyak (Top 3)
    catatan_populer = sorted(db_mongo, key=lambda x: x.get('views', 0), reverse=True)[:3]
    
    if not catatan_populer:
        print("Belum ada catatan tersedia.")
        return

    for cat in catatan_populer:
        print(f"- {cat['judul']} ({cat['views']} views)")
        
    # 3. Simpan hasil query tersebut ke Redis Cache untuk akses selanjutnya
    db_redis["cache:catatan_populer"] = catatan_populer
    save_data(REDIS_FILE, db_redis)
    print("[INFO] Data berhasil di-cache ke Redis untuk pencarian berikutnya.")

def main():
    # Pastikan file JSON awal terbentuk jika belum ada
    save_data(MONGO_FILE, load_data(MONGO_FILE, []))
    save_data(REDIS_FILE, load_data(REDIS_FILE, {"cache:catatan_populer": []}))
    
    while True:
        print("\n=== Aplikasi Catatan Populer ===")
        print("1. Buat Catatan (MongoDB)")
        print("2. Lihat Catatan Populer (Redis Cache)")
        print("3. Keluar")
        
        pilihan = input("Pilih menu (1/2/3): ")
        
        if pilihan == '1':
            buat_catatan()
        elif pilihan == '2':
            lihat_catatan_populer()
        elif pilihan == '3':
            print("Keluar dari aplikasi...")
            break
        else:
            print("Pilihan tidak valid, silakan coba lagi.")

if __name__ == "__main__":
    main()