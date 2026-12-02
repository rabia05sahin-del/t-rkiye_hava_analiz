from flask import Flask, jsonify, render_template, request
import requests
from datetime import datetime, timedelta
from threading import Lock

app = Flask(__name__)

# Türkiye'deki 81 ilin yaklaşık merkez koordinatları.
# Veriler il merkezleri için model tabanlı tahminlerdir.

CITIES = {
    "Adana": (37.0000, 35.3213),
    "Adıyaman": (37.7648, 38.2786),
    "Afyonkarahisar": (38.7507, 30.5567),
    "Ağrı": (39.7191, 43.0503),
    "Aksaray": (38.3687, 34.0370),
    "Amasya": (40.6539, 35.8330),
    "Ankara": (39.9334, 32.8597),
    "Antalya": (36.8969, 30.7133),
    "Ardahan": (41.1105, 42.7022),
    "Artvin": (41.1828, 41.8183),
    "Aydın": (37.8560, 27.8416),
    "Balıkesir": (39.6484, 27.8826),
    "Bartın": (41.6344, 32.3375),
    "Batman": (37.8812, 41.1351),
    "Bayburt": (40.2552, 40.2249),
    "Bilecik": (40.0567, 30.0665),
    "Bingöl": (38.8854, 40.4980),
    "Bitlis": (38.4006, 42.1095),
    "Bolu": (40.7358, 31.6061),
    "Burdur": (37.7203, 30.2906),
    "Bursa": (40.1885, 29.0610),
    "Çanakkale": (40.1553, 26.4142),
    "Çankırı": (40.6013, 33.6134),
    "Çorum": (40.5506, 34.9556),
    "Denizli": (37.7765, 29.0864),
    "Diyarbakır": (37.9144, 40.2306),
    "Düzce": (40.8438, 31.1565),
    "Edirne": (41.6771, 26.5557),
    "Elazığ": (38.6810, 39.2264),
    "Erzincan": (39.7500, 39.5000),
    "Erzurum": (39.9055, 41.2658),
    "Eskişehir": (39.7667, 30.5256),
    "Gaziantep": (37.0662, 37.3833),
    "Giresun": (40.9128, 38.3895),
    "Gümüşhane": (40.4603, 39.4814),
    "Hakkari": (37.5744, 43.7408),
    "Hatay": (36.2021, 36.1600),
    "Iğdır": (39.9237, 44.0450),
    "Isparta": (37.7648, 30.5566),
    "İstanbul": (41.0082, 28.9784),
    "İzmir": (38.4237, 27.1428),
    "Kahramanmaraş": (37.5858, 36.9371),
    "Karabük": (41.2061, 32.6204),
    "Karaman": (37.1759, 33.2287),
    "Kars": (40.6013, 43.0975),
    "Kastamonu": (41.3766, 33.7765),
    "Kayseri": (38.7205, 35.4826),
    "Kırıkkale": (39.8468, 33.5153),
    "Kırklareli": (41.7351, 27.2252),
    "Kırşehir": (39.1458, 34.1639),
    "Kilis": (36.7184, 37.1212),
    "Kocaeli": (40.7654, 29.9408),
    "Konya": (37.8746, 32.4932),
    "Kütahya": (39.4167, 29.9833),
    "Malatya": (38.3552, 38.3095),
    "Manisa": (38.6191, 27.4289),
    "Mardin": (37.3212, 40.7245),
    "Mersin": (36.8121, 34.6415),
    "Muğla": (37.2153, 28.3636),
    "Muş": (38.9462, 41.7539),
    "Nevşehir": (38.6244, 34.7239),
    "Niğde": (37.9698, 34.6766),
    "Ordu": (40.9839, 37.8764),
    "Osmaniye": (37.0742, 36.2478),
    "Rize": (41.0201, 40.5234),
    "Sakarya": (40.6940, 30.4358),
    "Samsun": (41.2867, 36.3300),
    "Siirt": (37.9333, 41.9500),
    "Sinop": (42.0268, 35.1551),
    "Sivas": (39.7477, 37.0179),
    "Şanlıurfa": (37.1674, 38.7955),
    "Şırnak": (37.5164, 42.4611),
    "Tekirdağ": (40.9780, 27.5110),
    "Tokat": (40.3167, 36.5500),
    "Trabzon": (41.0027, 39.7168),
    "Tunceli": (39.1079, 39.5401),
    "Uşak": (38.6823, 29.4082),
    "Van": (38.5012, 43.3730),
    "Yalova": (40.6500, 29.2667),
    "Yozgat": (39.8181, 34.8147),
    "Zonguldak": (41.4564, 31.7987)
}

API_URL = "https://air-quality-api.open-meteo.com/v1/air-quality"

CACHE_SECONDS = 600
cache = {}
cache_lock = Lock()


def get_city_air_quality(city_name):

    if city_name not in CITIES:
        raise ValueError("Geçersiz şehir adı.")

    now = datetime.utcnow()

    with cache_lock:
        cached = cache.get(city_name)

        if cached and now - cached["saved_at"] < timedelta(
            seconds=CACHE_SECONDS
        ):
            return cached["data"]

    lat, lon = CITIES[city_name]

    params = {
        "latitude": lat,
        "longitude": lon,
        "current": (
            "european_aqi,"
            "european_aqi_pm2_5,"
            "european_aqi_pm10,"
            "european_aqi_nitrogen_dioxide,"
            "european_aqi_sulphur_dioxide,"
            "european_aqi_ozone,"
            "pm2_5,pm10,"
            "nitrogen_dioxide,sulphur_dioxide,"
            "ozone,carbon_monoxide"
        ),
        "timezone": "Europe/Istanbul"
    }

    response = requests.get(
        API_URL,
        params=params,
        timeout=25
    )

    response.raise_for_status()

    payload = response.json()

    if "current" not in payload:
        raise RuntimeError(
            "Hava kalitesi servisi geçerli veri döndürmedi."
        )

    result = {
        "city": city_name,
        "latitude": lat,
        "longitude": lon,
        "current": payload["current"],
        "note": (
            "Veriler Open-Meteo Air Quality API üzerinden alınan "
            "model tabanlı tahminlerdir. İl merkezinin yaklaşık "
            "koordinatını temsil eder; il genelinin ortalaması "
            "veya doğrudan ölçüm istasyonu verisi değildir."
        )
    }

    with cache_lock:
        cache[city_name] = {
            "saved_at": now,
            "data": result
        }

    return result


@app.get("/")
def home():
    return render_template("index.html")


@app.get("/api/cities")
def api_cities():

    return jsonify({
        "cities": [
            {
                "name": name,
                "lat": coords[0],
                "lng": coords[1]
            }
            for name, coords in CITIES.items()
        ]
    })


@app.get("/api/air-quality")
def api_air_quality():

    city = request.args.get("city", "").strip()

    if not city:
        return jsonify({
            "error": "Şehir parametresi gereklidir."
        }), 400

    try:
        return jsonify(
            get_city_air_quality(city)
        )

    except ValueError as exc:
        return jsonify({
            "error": str(exc)
        }), 400

    except requests.RequestException:
        app.logger.exception(
            "Open-Meteo bağlantı hatası"
        )

        return jsonify({
            "error": (
                "Hava kalitesi servisine şu anda "
                "ulaşılamıyor. Biraz sonra tekrar deneyin."
            )
        }), 502

    except Exception:
        app.logger.exception(
            "Hava kalitesi verisi alınamadı"
        )

        return jsonify({
            "error": (
                "Hava kalitesi verisi alınırken "
                "bir hata oluştu."
            )
        }), 500


if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )