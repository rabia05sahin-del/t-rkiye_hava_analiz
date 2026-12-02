# Türkiye Hava Analiz Projesi

Flask tabanlı ilk çalışan sürüm. Ana sayfa, Open-Meteo Air Quality API üzerinden sekiz şehir için güncel model tabanlı hava kalitesi verilerini getirir.

## Özellikler
- Elektrik mavisi açık tema
- Leaflet üzerinde şehir işaretçileri
- Avrupa Hava Kalitesi İndeksi (European AQI)
- PM2.5, PM10, NO2, SO2, O3 ve CO değerleri
- Şehir seçimi ve harita katmanı seçimi
- JSON API: `/api/air-quality?city=Ankara`
- Toplu veri API'si: `/api/overview`

## Kurulum (Windows / PowerShell)

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

Tarayıcıda `http://127.0.0.1:5000` adresini aç.

## Veri kaynağı ve önemli not

Veriler Open-Meteo Air Quality API üzerinden alınır. Hava kalitesi tahminleri Copernicus Atmosphere Monitoring Service (CAMS) model çıktısına dayanır. Bunlar doğrudan yer istasyonu ölçümü değildir. Kaynak: https://open-meteo.com/en/docs/air-quality-api

Open-Meteo API dokümantasyonu: https://open-meteo.com/en/docs/air-quality-api

İlk sürüm sekiz şehir içerir. Sonraki aşamada şehir kapsamı genişletilebilir.
