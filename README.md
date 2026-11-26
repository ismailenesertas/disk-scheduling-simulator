# 💽 Disk Zamanlama Algoritmaları Simülatörü

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat-square&logo=python&logoColor=white)
![CustomTkinter](https://img.shields.io/badge/GUI-CustomTkinter-2563EB?style=flat-square)
![Matplotlib](https://img.shields.io/badge/Grafik-Matplotlib-059669?style=flat-square)

İşletim Sistemleri dersi kapsamında geliştirilen bu proje, 6 klasik disk zamanlama algoritmasını (**FCFS, SSTF, SCAN, C-SCAN, LOOK, C-LOOK**) simüle eder; toplam kafa hareketi ve ortalama arama mesafesi metriklerini hesaplayarak masaüstü arayüzde ve komut satırında görselleştirir.

📄 **Detaylı Akademik Rapor:** [RAPOR.md](./RAPOR.md)

---

## ✨ Özellikler

- **6 Temel Algoritma:** FCFS, SSTF, SCAN, C-SCAN, LOOK ve C-LOOK algoritmalarının aynı istek kuyruğu üzerinde karşılaştırmalı çalıştırılması.
- **Katmanlı Mimari:** Çekirdek algoritma motoru (`disk_scheduler.py`) ile görsel arayüz (`gui.py`) birbirinden ayrıdır; her iki mod aynı hesaplama fonksiyonlarını kullanır.
- **Hazır & Özel Test Senaryoları:**
  - Klasik ders kitabı referans senaryosu (*Silberschatz: 0–199, kafa=53*)
  - Rastgele yoğun yük stres testi (25 istek, sabit `seed=42`)
  - Uç kümeleme / *starvation* senaryosu
  - Özel disk boyutu, kafa konumu, yön (`right`/`left`) ve istek kuyruğu girişi
- **Yüksek Çözünürlüklü Çıktı:** Tüm kafa hareket yolları ve karşılaştırma grafikleri tek tıkla `outputs/` klasörüne `.png` olarak aktarılır.

---

## 🚀 Kurulum ve Çalıştırma

### Tek Komutla Hızlı Başlatma (Windows PowerShell)
Sanal ortamı (`venv`) otomatik oluşturur, bağımlılıkları kurar ve masaüstü arayüzü açar:

```powershell
if (!(Test-Path venv)) { python -m venv venv }; .\venv\Scripts\pip.exe install -q -r requirements.txt; .\venv\Scripts\python.exe gui.py
```

### Adım Adım Manuel Çalıştırma

```powershell
# 1. Sanal ortamı oluştur ve aktif et
python -m venv venv
.\venv\Scripts\Activate.ps1

# 2. Bağımlılıkları yükle
pip install -r requirements.txt

# 3. Masaüstü arayüzünü (GUI) başlat
python gui.py

# Alternatif: Komut satırı (CLI) modunu başlat
python disk_scheduler.py
```

---

## 📂 Proje Yapısı

```text
Ismail_Enes_Ertas_Disk_Scheduling/
├── disk_scheduler.py      # Algoritma motoru, metrik hesaplama ve CLI
├── gui.py                 # CustomTkinter + Matplotlib masaüstü arayüzü
├── requirements.txt       # Python bağımlılıkları (matplotlib, customtkinter)
├── README.md              # Proje tanıtım ve çalıştırma kılavuzu
├── RAPOR.md               # Problem tanımı, çıktılar ve performans analizi raporu
├── .gitignore             # Sanal ortam ve önbellek hariç tutma kuralları
└── outputs/               # Üretilen .png kafa hareketi ve karşılaştırma grafikleri
```

---

## 📊 Örnek Çıktı Önizlemesi (Klasik Senaryo)

| Algoritma | Toplam Kafa Hareketi | Ortalama Arama Mesafesi | FCFS'ye Göre Değişim |
| :--- | :---: | :---: | :---: |
| **FCFS** | 640 silindir | 80.00 | Referans |
| **SSTF** | **236 silindir** | **29.50** | **-%63.1** |
| **SCAN** | 331 silindir | 41.38 | -%48.3 |
| **C-SCAN** | 382 silindir | 47.75 | -%40.3 |
| **LOOK** | 299 silindir | 37.38 | -%53.3 |
| **C-LOOK** | 322 silindir | 40.25 | -%49.7 |

---

## 👤 Geliştirici

**İsmail Enes Ertaş**  
Karadeniz Teknik Üniversitesi — Yazılım Mühendisliği