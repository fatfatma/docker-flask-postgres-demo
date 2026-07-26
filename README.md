# Flask + PostgreSQL + Nginx Docker Demo

Docker Compose ile birlikte çalışan çok konteynerli küçük bir uygulama:
bir Flask backend, bir PostgreSQL veritabanı, veritabanını görsel olarak
incelemek için pgAdmin, ve statik dosyaları servis edip API isteklerini
backend'e yönlendiren bir Nginx frontend.

## Mimari

| Servis     | Görevi                                             | Port   |
|------------|-----------------------------------------------------|--------|
| `frontend` | Nginx — statik arayüzü servis eder, `/api` isteklerini `web`'e yönlendirir | 8080 |
| `web`      | Flask — HTML sayfaları ve JSON API                  | 5000   |
| `db`       | PostgreSQL — verinin tutulduğu yer                  | 5432   |
| `pgadmin`  | Veritabanını tarayıcıdan görsel incelemek için       | 5050   |

Tarayıcı `frontend`'e (8080) bağlanır. Frontend hem statik dosyaları
(`index.html`, `app.js`, `style.css`) servis eder hem de `/api/...`
isteklerini arka planda `web` konteynerine (Flask, 5000) iletir. Flask,
`db` konteynerindeki (Postgres, 5432) `kayitlar` tablosuna okuma/yazma
yapar.

## Teknolojiler

- Python 3.11, Flask, psycopg2-binary, gunicorn
- PostgreSQL 15
- Nginx (statik dosya + reverse proxy)
- pgAdmin 4
- Docker, Docker Compose

## Nasıl Çalıştırılır

Önce `.env.example` dosyasını `.env` olarak kopyalayın, gerekirse şifreyi
değiştirin.

```bash
docker-compose up --build
```

Ardından:

- **Uygulama arayüzü:** http://localhost:8080
- **Ham Flask/HTML sayfaları:** http://localhost:5000
- **pgAdmin (veritabanı arayüzü):** http://localhost:5050
  - Giriş: `admin@admin.com` / `.env`'deki `DB_PASSWORD`
  - Sunucu eklerken Host: `db`, Port: `5432`, Database: `testdb`

### API uçları (frontend'in kullandığı)

- `GET /api/liste` — tüm kayıtları JSON olarak döner
- `POST /api/ekle` — `{"icerik": "..."}` gövdesiyle yeni kayıt ekler

### Geliştirme / Üretim modu

`docker-compose.override.yml`, `docker-compose up` çalıştırıldığında
otomatik uygulanır ve `web` konteynerinde `python app.py` (canlı kod
değişikliği + debug) çalıştırır. Üretime daha yakın çalıştırmak için
override'ı devre dışı bırakıp gunicorn tabanlı varsayılan komutu
kullanın:

```bash
docker-compose -f docker-compose.yml up --build
```

## Yapı

```
docker/
├── app.py                        # Flask uygulaması (HTML + JSON API)
├── Dockerfile                    # web servisi için multi-stage build
├── requirements.txt
├── docker-compose.yml            # web, db, pgadmin, frontend tanımları
├── docker-compose.override.yml   # geliştirme modu ayarları
├── .env.example                  # örnek ortam değişkenleri
├── .github/workflows/ci.yml      # otomatik build + smoke test
└── frontend/
    ├── Dockerfile                # nginx tabanlı imaj
    ├── nginx.conf                # statik servis + /api reverse proxy
    ├── index.html
    ├── app.js
    └── style.css
```