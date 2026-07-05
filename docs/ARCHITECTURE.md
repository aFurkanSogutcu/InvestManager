# InvestManager mimarisi

## Backend

- `app/main.py`: yalnızca uygulama fabrikasını dışa açar.
- `app/core/`: FastAPI kurulumu, middleware ve yaşam döngüsü.
- `app/api/routes/`: HTTP parametreleri ve response modelleri.
- `app/services/`: piyasa sorguları, analiz, tavsiye ve snapshot iş kuralları.
- `app/providers/`: Yahoo/harici veri sağlayıcı adaptörleri.
- `app/repositories/`: dosya, cache ve ileride veritabanı erişimi.
- `app/models.py`: Pydantic veri sözleşmeleri.

Router dış veri kaynağını doğrudan çağırmaz. Akış `route → service → provider/repository`
şeklindedir. Yeni veri sağlayıcıları provider arayüzü arkasında değiştirilmelidir.

## Frontend

- `routes/`: URL ile sayfa eşleştirme.
- `pages/`: sayfa seviyesindeki veri ve yerleşim.
- `components/`: tekrar kullanılabilir görsel bileşenler.
- `hooks/`: tekrar kullanılan state/effect davranışları.
- `services/`: backend istemcisi.
- `store/`: kullanıcı ve uygulama tercihleri.
- `config/`: navigation gibi statik uygulama tanımları.

Sayfalar doğrudan `fetch` kullanmaz; `services/api.ts` üzerinden veri alır. Tekrarlanan
arama davranışı `useStockSearch` gibi hook'larda tutulur.

## Sonraki altyapı adımları

1. `models.py` dosyasını `schemas/market.py`, `schemas/company.py` olarak ayırmak.
2. TradingView ve RSS kodlarını ayrı provider sınıflarına taşımak.
3. Repository arayüzlerine PostgreSQL ve Redis implementasyonları eklemek.
4. React Router ve sayfa bazlı lazy loading kullanmak.
5. Provider, service ve API katmanlarına ayrı test paketleri eklemek.
