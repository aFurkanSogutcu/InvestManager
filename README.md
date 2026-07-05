# InvestManager

BIST ve global piyasaları takip etmek, şirketlerin finansal metriklerini incelemek,
fiyat grafiklerini karşılaştırmak ve açıklanabilir nicel taramalar yapmak için
geliştirilen FastAPI + React dashboard uygulaması.

> Bu proje kişisel yatırım tavsiyesi üretmez. Puanlar ve sınıflandırmalar yalnızca
> tanımlı matematiksel kurallarla hazırlanan araştırma/ön eleme sonuçlarıdır.

## Özellikler

- Dinamik BIST 30, BIST 50, BIST 100 ve BIST Tüm üyelikleri
- NASDAQ ve ABD piyasası görünümü
- Piyasa değeri, hacim, F/K, PD/DD, satış ve net kâr tabloları
- Günlükten tüm zamanlara kadar etkileşimli şirket grafikleri
- Şirket detay ve finansal analiz sayfaları
- Açıklanabilir nicel yatırım adayı puanlaması
- Haftalık kazanan/kaybeden snapshot'ları
- Türkçe ekonomi haberleri
- Favoriler, para birimi seçimi ve açık/koyu tema
- Responsive masaüstü, tablet ve mobil arayüz

## Teknolojiler

- Backend: Python, FastAPI, Pydantic, HTTPX
- Frontend: React, TypeScript, Vite, Material UI, Recharts
- Veri adaptörleri: TradingView Scanner, Yahoo Finance ve Türkçe RSS kaynakları

## Kurulum

Gereksinimler: Python 3.11+ ve Node.js 20+.

### Backend

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
uvicorn app.main:app --reload --app-dir backend
```

- API: http://localhost:8000
- Swagger: http://localhost:8000/docs

### Frontend

Yeni bir terminalde:

```bash
cd frontend
npm install
npm run dev
```

Arayüz: http://localhost:5173

## Yapılandırma

Varsayılan veri modu `live` değeridir. İnternetsiz arayüz geliştirme için:

```bash
MARKET_DATA_MODE=demo uvicorn app.main:app --reload --app-dir backend
```

Yerel değişkenler `.env` dosyasında tutulabilir. `.env` ve çalışma sırasında üretilen
snapshot dosyaları Git tarafından takip edilmez.

## Mimari

Backend; route, service, provider ve repository katmanlarına ayrılmıştır. Frontend;
page, component, hook, service, store ve route katmanlarını kullanır.

Ayrıntılı açıklama için [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) dosyasına bakın.

## Veri notları

TradingView ve Yahoo endpoint'leri geliştirme amaçlı adaptörlerdir. Uygulama ticari
veya herkese açık üretim ortamına taşınmadan önce lisanslı piyasa verisi sağlayıcısı,
kalıcı veritabanı, kullanıcı kimlik doğrulaması ve hata izleme altyapısı eklenmelidir.
