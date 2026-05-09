import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import sys

# --- 1. Konfigurasi Analisis ---

NAMA_FILE_CSV = './data/Production_Planning_AI_Dataset_3000.csv'
BIAYA_DOWNTIME_PER_JAM = 500000  # Asumsi: IDR 500.000 / jam

def load_and_clean_data(file_path):
    """
    Memuat dan membersihkan data dari file CSV.
    Fokus pada kolom 'Disruption_Duration_Hours'.
    """
    try:
        df = pd.read_csv(file_path)
        print(f"Berhasil memuat data '{file_path}'. Total baris: {len(df)}")
        
        # ELABORASI: Membersihkan data 'Disruption_Duration_Hours'
        # Mengubah ke numerik. 'coerce' akan mengubah error (misal: teks) jadi NaN
        # 'fillna(0)' mengubah NaN (data kosong) menjadi 0 jam.
        df['Disruption_Duration_Hours'] = pd.to_numeric(df['Disruption_Duration_Hours'], errors='coerce').fillna(0)
        
        # Cek apakah kolom kunci ada
        required_cols = ['Work_Center', 'Disruption_Type', 'Disruption_Duration_Hours', 'Product_Name', 'Routing_Step']
        if not all(col in df.columns for col in required_cols):
            print(f"Error: Data tidak memiliki kolom yang dibutuhkan. Pastikan ada: {required_cols}")
            sys.exit()
            
        return df
    except FileNotFoundError:
        print(f"ERROR: File '{file_path}' tidak ditemukan.")
        sys.exit()
    except Exception as e:
        print(f"ERROR saat memuat data: {e}")
        sys.exit()

def analyze_reactive_maintenance(df, cost_per_hour):
    """
    Menganalisis data REAKTIF (Machine Breakdown) untuk menghitung
    Total Downtime, Frekuensi, dan Dampak Biaya per mesin.
    """
    print("\n--- Menganalisis Data Reactive Maintenance ---")
    
    # 1. Filter data untuk insiden 'Machine Breakdown' (Ini adalah data REAKTIF)
    df_downtime = df[df['Disruption_Type'] == 'Machine Breakdown'].copy()
    
    if df_downtime.empty:
        print("Tidak ditemukan data 'Machine Breakdown'. Analisis dihentikan.")
        return None

    print(f"Ditemukan {len(df_downtime)} insiden 'Machine Breakdown'.")

    # 2. Agregasi data berdasarkan 'Work_Center' (Mesin)
    # ELABORASI: Kita hitung 'sum' (total jam) dan 'count' (frekuensi)
    agg_stats = df_downtime.groupby('Work_Center').agg(
        Total_Downtime_Hours=('Disruption_Duration_Hours', 'sum'),
        Breakdown_Frequency=('Disruption_Duration_Hours', 'count')
    )
    
    # 3. Hitung dampak biaya
    agg_stats['Estimated_Cost'] = agg_stats['Total_Downtime_Hours'] * cost_per_hour
    
    # 4. Urutkan berdasarkan biaya tertinggi
    agg_stats = agg_stats.sort_values(by='Estimated_Cost', ascending=False)
    
    # 5. Filter mesin yang tidak pernah downtime (walaupun seharusnya sudah terfilter)
    agg_stats = agg_stats[agg_stats['Estimated_Cost'] > 0]
    
    return agg_stats

def visualize_downtime_analysis(downtime_stats):
    """
    Membuat visualisasi dari hasil analisis downtime.
    ELABORASI: Membuat 2 plot berdampingan (subplot) untuk
    Dampak Biaya (Total) vs. Frekuensi Kerusakan.
    """
    if downtime_stats is None or downtime_stats.empty:
        print("Tidak ada data untuk divisualisasikan.")
        return

    print("Membuat visualisasi 'downtime_analysis.png'...")
    plt.style.use('ggplot')
    
    # Membuat 2 area plot (1 baris, 2 kolom), dengan ukuran total 20x8 inci
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(20, 8))
    fig.suptitle('Analisis Dampak & Frekuensi Machine Downtime', fontsize=22, weight='bold')

    # --- Plot 1: Dampak Biaya (Prioritas Bisnis) ---
    # Data diurutkan berdasarkan Biaya
    data_by_cost = downtime_stats['Estimated_Cost'].sort_values(ascending=False)
    data_by_cost.plot(kind='bar', ax=ax1, color='red')
    
    ax1.set_title('1. Dampak Biaya per Mesin (Total Kerugian)', fontsize=16)
    ax1.set_ylabel('Estimasi Biaya (IDR)')
    ax1.tick_params(axis='x', rotation=60)
    # Format Sumbu Y agar mudah dibaca (Juta)
    formatter = mticker.FuncFormatter(lambda x, p: f'IDR {x/1_000_000:.1f} Jt')
    ax1.yaxis.set_major_formatter(formatter)

    # --- Plot 2: Frekuensi Kerusakan (Prioritas Preventive) ---
    # Data diurutkan berdasarkan Frekuensi
    data_by_freq = downtime_stats['Breakdown_Frequency'].sort_values(ascending=False)
    data_by_freq.plot(kind='bar', ax=ax2, color='orange')
    
    ax2.set_title('2. Frekuensi Kerusakan per Mesin (Sering Bermasalah)', fontsize=16)
    ax2.set_ylabel('Jumlah Insiden Kerusakan')
    ax2.tick_params(axis='x', rotation=60)

    plt.tight_layout(rect=[0, 0.03, 1, 0.93]) # Menyesuaikan layout
    
    # Simpan file gambar
    plt.savefig('downtime_analysis.png')
    print("Visualisasi berhasil disimpan ke 'downtime_analysis.png'")

def generate_preventive_recommendations(downtime_stats):
    """
    Mencetak rekomendasi strategi PREVENTIVE berdasarkan data reaktif.
    """
    if downtime_stats is None or downtime_stats.empty:
        return
        
    print("\n--- Rekomendasi Strategi Preventive (Dari Reaktif -> Preventif) ---")
    
    # 1. Cari mesin dengan biaya kerugian tertinggi
    top_cost_machine = downtime_stats.iloc[0]
    print(f"🥇 PRIORITAS 1 (Biaya): Mesin '{top_cost_machine.name}'")
    print(f"   -> Menyebabkan kerugian terbesar: IDR {top_cost_machine['Estimated_Cost']:,.0f}")
    print(f"   -> Total downtime: {top_cost_machine['Total_Downtime_Hours']:.1f} jam.")
    print("   -> REKOMENDASI: Segera lakukan inspeksi mendalam. Mungkin perlu upgrade/penggantian.")

    # 2. Cari mesin yang paling sering rusak
    top_freq_machine = downtime_stats.sort_values(by='Breakdown_Frequency', ascending=False).iloc[0]
    print(f"\n🥈 PRIORITAS 2 (Frekuensi): Mesin '{top_freq_machine.name}'")
    print(f"   -> Paling sering rusak: {top_freq_machine['Breakdown_Frequency']} kali insiden.")
    print("   -> REKOMENDASI: Tingkatkan frekuensi maintenance rutin (Preventive Maintenance).")
    print("   -> Cek apakah ada masalah pada spare part atau prosedur operasi.")

def discuss_predictive_potential(df):
    """
    ELABORASI: Menganalisis data untuk mencari pola
    sebagai langkah awal menuju PREDICTIVE Maintenance.
    """
    print("\n--- Menjajaki Potensi Predictive Maintenance ---")
    df_downtime = df[df['Disruption_Type'] == 'Machine Breakdown']
    
    if df_downtime.empty:
        print("Tidak ada data breakdown untuk dianalisis.")
        return

    # Apakah breakdown sering terjadi saat memproses PRODUK tertentu?
    print("\nProduk yang Paling Sering Terkait dengan Breakdown:")
    product_correlation = df_downtime['Product_Name'].value_counts().head(5)
    print(product_correlation)
    print("   -> INSIGHT: Jika 1-2 produk dominan, mungkin setting mesin untuk produk tsb")
    print("      menyebabkan stress berlebih. Ini adalah sinyal PREDICTIVE.")

    # Apakah breakdown sering terjadi di LANGKAH (Routing) tertentu?
    print("\nLangkah Proses (Routing) yang Paling Sering Terkait dengan Breakdown:")
    routing_correlation = df_downtime['Routing_Step'].value_counts().head(5)
    print(routing_correlation)
    print("   -> INSIGHT: Jika 1-2 langkah dominan (misal: 'Milling' atau 'Cutting'),")
    print("      fokuskan sensor (suhu, getaran) di mesin pada langkah tsb.")

def main():
    """
    Fungsi utama untuk menjalankan seluruh alur analisis.
    """
    # 1. Muat dan Bersihkan Data
    df = load_and_clean_data(NAMA_FILE_CSV)
    
    # 2. Analisis Data Reaktif
    downtime_stats = analyze_reactive_maintenance(df, BIAYA_DOWNTIME_PER_JAM)
    
    if downtime_stats is not None:
        print("\n--- Hasil Analisis Downtime per Mesin ---")
        print(downtime_stats)
        print("------------------------------------------")
        
        # Total kerugian
        total_loss = downtime_stats['Estimated_Cost'].sum()
        print(f">>> Total Estimasi Kerugian Bisnis: IDR {total_loss:,.0f}")
        print("------------------------------------------")

    # 3. Visualisasi Hasil
    visualize_downtime_analysis(downtime_stats)
    
    # 4. Berikan Rekomendasi (Dari Reaktif -> Preventif)
    generate_preventive_recommendations(downtime_stats)
    
    # 5. Cari Potensi (Preventif -> Prediktif)
    discuss_predictive_potential(df)

# Menjalankan fungsi main
if __name__ == "__main__":
    main()