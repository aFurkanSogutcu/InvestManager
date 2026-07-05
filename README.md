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

## Veri notları

TradingView ve Yahoo endpoint'leri geliştirme amaçlı adaptörlerdir. Uygulama ticari
veya herkese açık üretim ortamına taşınmadan önce lisanslı piyasa verisi sağlayıcısı,
kalıcı veritabanı, kullanıcı kimlik doğrulaması ve hata izleme altyapısı eklenmelidir.
