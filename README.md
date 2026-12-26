# RevoShop

Backend REST API untuk Project Back End RevoU, menggunakan Flask, SQLAlchemy, dan PostgreSQL.

Ini checkpoint terakhir dari project RevoShop. Dibangun di atas Checkpoint 1 (desain database) dan Checkpoint 2 (Flask + SQLAlchemy + migrasi), dan jalannya di lokal.

---

## Daftar Isi

1. [Gambaran Umum](#gambaran-umum)
2. [Fitur yang Sudah Dibuat](#fitur-yang-sudah-dibuat)
3. [Teknologi yang Dipakai](#teknologi-yang-dipakai)
4. [Struktur Project](#struktur-project)
5. [Desain Database](#desain-database)
6. [Daftar Endpoint](#daftar-endpoint)
7. [Cara Menjalankan di Lokal](#cara-menjalankan-di-lokal)
8. [Menjalankan Test](#menjalankan-test)
9. [Screenshot](#screenshot)

---

## Gambaran Umum

Lewat API ini, client bisa:

- daftar dan login sebagai user (role default: `customer`)
- ngatur kategori dan produk
- bikin order yang isinya beberapa produk, dengan harga satuan dan stok yang diurus otomatis
- lihat detail order lengkap dengan item dan info produknya

Belum ada autentikasi token atau session. Sesuai catatan di tugas, "user yang lagi login" cukup diwakili lewat `user_id` yang dikirim client, entah di body (`POST /orders`) atau di query string (`GET /orders?user_id=1`).

---

## Fitur yang Sudah Dibuat

- **CRUD lengkap** buat produk, kategori, dan order (order: create, read, delete).
- **Relasi many-to-many** antara order dan produk lewat tabel `order_items`, yang juga nyimpen `quantity` dan `unit_price` tiap baris.
- **Bikin order dalam satu transaksi**: cek user dan semua produk, cek stok, bikin order beserta item-nya, lalu kurangi stok. Kalau ada satu langkah yang gagal, semuanya dibatalkan (rollback).
- **Riwayat harga**: `unit_price` disalin dari harga produk saat order dibuat, jadi order lama nggak ikut berubah kalau harga produk diganti nanti.
- **Validasi data**: field wajib, tipe data, string nggak boleh kosong, batas panjang, harga dan stok nggak boleh negatif, quantity harus lebih dari 0. Kode status: `400` buat input yang salah bentuk atau kurang, `422` buat input yang bentuknya benar tapi nilainya nggak valid.
- **Error handling pakai `try/except`**: `IntegrityError` (`400`/`409`), `SQLAlchemyError` (`500`), dan `Exception` umum sebagai jaring pengaman (`500`). Session selalu di-rollback kalau gagal, dan semua error dibalas dalam bentuk JSON.
- **Penjaga hapus produk**: produk yang masih terhubung ke order nggak bisa dihapus (`400`).
- **Integritas data**: kategori yang masih punya produk nggak bisa dihapus (`409`), dan nama kategori harus unik.
- **Password di-hash** pakai Werkzeug, dan hash-nya nggak pernah ikut dikirim di response.
- **Migrasi database** pakai Flask-Migrate, termasuk migrasi buat nambah kolom `role` di `users` tanpa ngerusak data lama (`server_default='customer'`).
- **Test otomatis** pakai pytest, dengan database test terpisah supaya data asli aman.

---

## Teknologi yang Dipakai

| Teknologi                     | Kegunaan                     |
| ----------------------------- | ---------------------------- |
| Python 3                      | Bahasa pemrograman           |
| Flask                         | Web framework                |
| Flask-SQLAlchemy / SQLAlchemy | ORM dan akses database       |
| Flask-Migrate (Alembic)       | Migrasi database             |
| PostgreSQL                    | Database relasional          |
| pgAdmin 4                     | Ngecek dan ngatur database   |
| psycopg2-binary               | Driver PostgreSQL            |
| pytest                        | Test otomatis                |
| python-dotenv                 | Baca konfigurasi dari `.env` |
| Postman                       | Nyoba API secara manual      |

---

## Struktur Project

```
revoshop-database/
├── app/
│   ├── __init__.py          # create_app() (application factory)
│   ├── config.py            # Config dan TestConfig
│   ├── extensions.py        # instance db dan migrate
│   ├── models/
│   │   ├── __init__.py
│   │   ├── user.py          # User
│   │   ├── category.py      # Category
│   │   ├── product.py       # Product
│   │   └── order.py         # Order dan tabel order_items
│   └── routes/
│       ├── user_routes.py
│       ├── auth_routes.py
│       ├── product_routes.py
│       ├── category_routes.py
│       └── order_routes.py
├── migrations/              # riwayat migrasi Flask-Migrate / Alembic
├── tests/
│   ├── conftest.py          # fixture (app test, client, data awal)
│   └── test_api.py
├── docs/                    # screenshot Postman, pgAdmin, dan terminal
├── .env.example             # template variabel environment
├── .gitignore
├── requirements.txt
├── run.py                   # titik masuk aplikasi
├── schema.sql, seed.sql, queries.sql, erd.png.png   # file Checkpoint 1
└── README.md
```

---

## Desain Database

Ada lima tabel, semuanya dikelola lewat migrasi:

| Tabel         | Kolom utama                                                                                                   |
| ------------- | ------------------------------------------------------------------------------------------------------------- |
| `users`       | `id`, `username`, `email` (unik), `password_hash`, `created_at`, `role` (default `customer`)                  |
| `categories`  | `id`, `name` (unik), `description`                                                                            |
| `products`    | `id`, `category_id` (FK), `name`, `description`, `price`, `stock`, `created_at`                               |
| `orders`      | `id`, `user_id` (FK), `status`, `ordered_at`                                                                  |
| `order_items` | `order_id` (FK), `product_id` (FK), `quantity`, `unit_price` (primary key gabungan `order_id` + `product_id`) |

Relasi dan constraint:

- Satu user punya banyak order (`ON DELETE RESTRICT`).
- Satu kategori punya banyak produk (`ON DELETE RESTRICT`).
- Order dan produk berelasi many-to-many lewat `order_items`. Hapus order otomatis ikut hapus item-nya (`ON DELETE CASCADE`), tapi hapus produk yang dipakai di order akan ditolak (`ON DELETE RESTRICT`).
- Constraint `CHECK`: `price >= 0`, `stock >= 0`, `quantity > 0`, `unit_price >= 0`, dan `status` harus salah satu dari `pending`, `paid`, `shipped`, `completed`, `cancelled`.

Diagram ERD dari Checkpoint 1 ada di `erd.png.png`.

> Catatan: `schema.sql` itu desain awal dari Checkpoint 1. Database yang dipakai API dibuat lewat migrasi di folder `migrations/`, bukan dari `schema.sql`.

---

## Daftar Endpoint

### Modul User

| Method | Endpoint      | Fungsi                                   | Sukses | Error    |
| ------ | ------------- | ---------------------------------------- | ------ | -------- |
| POST   | `/users`      | Daftar user baru (`/register` juga bisa) | 201    | 400, 409 |
| POST   | `/auth/login` | Login pakai email dan password           | 200    | 400, 401 |
| GET    | `/users/<id>` | Ambil user berdasarkan id                | 200    | 404      |

### Modul Produk

| Method | Endpoint         | Fungsi                                          | Sukses | Error    |
| ------ | ---------------- | ----------------------------------------------- | ------ | -------- |
| POST   | `/products`      | Bikin produk                                    | 201    | 400, 422 |
| GET    | `/products`      | Lihat semua produk                              | 200    | 500      |
| GET    | `/products/<id>` | Lihat satu produk                               | 200    | 404      |
| PUT    | `/products/<id>` | Update produk (boleh sebagian field)            | 200    | 400, 404 |
| DELETE | `/products/<id>` | Hapus produk (ditolak kalau masih ada di order) | 200    | 400, 404 |

### Modul Kategori

| Method | Endpoint           | Fungsi                           | Sukses | Error         |
| ------ | ------------------ | -------------------------------- | ------ | ------------- |
| POST   | `/categories`      | Bikin kategori                   | 201    | 400, 409      |
| GET    | `/categories`      | Lihat semua kategori             | 200    |               |
| GET    | `/categories/<id>` | Lihat kategori beserta produknya | 200    | 404           |
| PUT    | `/categories/<id>` | Update kategori                  | 200    | 400, 404, 409 |
| DELETE | `/categories/<id>` | Hapus kategori                   | 200    | 404, 409      |

### Modul Order

| Method | Endpoint               | Fungsi                                            | Sukses | Error         |
| ------ | ---------------------- | ------------------------------------------------- | ------ | ------------- |
| POST   | `/orders`              | Bikin order buat seorang user                     | 201    | 400, 404, 422 |
| GET    | `/orders?user_id=<id>` | Lihat semua order milik satu user                 | 200    | 400           |
| GET    | `/orders/<id>`         | Lihat order lengkap dengan item dan detail produk | 200    | 404           |
| DELETE | `/orders/<id>`         | Hapus order                                       | 200    | 404           |

### Contoh: bikin order

`POST /orders`

```json
{
  "user_id": 1,
  "items": [
    { "product_id": 2, "quantity": 1 },
    { "product_id": 4, "quantity": 2 }
  ]
}
```

Response `201 Created`:

```json
{
  "id": 11,
  "user_id": 1,
  "customer_name": "Budi Santoso",
  "status": "pending",
  "total": 1450000.0,
  "ordered_at": "2026-12-26T13:31:45+07:00",
  "items": [
    {
      "product_id": 2,
      "product_name": "Mechanical Keyboard",
      "quantity": 1,
      "unit_price": 750000.0,
      "subtotal": 750000.0
    },
    {
      "product_id": 4,
      "product_name": "Jaket Denim",
      "quantity": 2,
      "unit_price": 350000.0,
      "subtotal": 700000.0
    }
  ]
}
```

Kemungkinan gagal: `404` kalau user atau produknya nggak ada, `422` kalau stok kurang atau quantity nggak positif, `400` kalau `items` kosong atau formatnya salah. Kalau order gagal, stok nggak berubah sama sekali.

---

## Cara Menjalankan di Lokal

### Yang perlu disiapkan

- Python 3.10 atau lebih baru
- PostgreSQL dan pgAdmin 4
- Git

### 1. Clone repo

```bash
git clone https://github.com/Salvatoris/revoshop-database.git
cd revoshop-database
```

### 2. Bikin dan aktifkan virtual environment

Windows (PowerShell):

```powershell
python -m venv venv
venv\Scripts\activate
```

macOS / Linux:

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependency

```bash
pip install -r requirements.txt
```

### 4. Bikin database

Di pgAdmin (atau `psql`), bikin dua database kosong:

```sql
CREATE DATABASE revoshop_db;
CREATE DATABASE revoshop_test;
```

### 5. Atur environment variable

Salin template-nya, lalu isi dengan kredensial PostgreSQL kamu:

```bash
# Windows
copy .env.example .env
# macOS / Linux
cp .env.example .env
```

Isi `.env` kira-kira begini (ganti `USER` dan `PASSWORD`):

```
DATABASE_URL=postgresql+psycopg2://USER:PASSWORD@localhost:5432/revoshop_db
TEST_DATABASE_URL=postgresql+psycopg2://USER:PASSWORD@localhost:5432/revoshop_test
```

`.env` sudah masuk `.gitignore`, jadi jangan sampai ke-commit.

### 6. Jalankan migrasi

```bash
flask --app run db upgrade
flask --app run db current
```

`db current` harus nampilin revision terbaru diikuti `(head)`. Perintah ini bikin lima tabel (`users`, `categories`, `products`, `orders`, `order_items`) plus `alembic_version`.

### 7. (Opsional) Isi data contoh

Jalankan `seed.sql` di Query Tool pgAdmin pada `revoshop_db`. File ini ngisi contoh user, kategori, produk, order, dan order item. Jalankan hanya di database yang masih kosong, karena `seed.sql` ngandelin id yang mulai dari 1. User dari seed punya hash password palsu, jadi nggak bisa dipakai login. Kalau mau coba login, daftar dulu lewat `POST /users`.

### 8. Jalankan server

```bash
flask --app run run
```

(`python run.py` juga bisa.) API jalan di `http://127.0.0.1:5000`. Buat ngecek cepat, buka `GET http://127.0.0.1:5000/products`, harusnya keluar list JSON.

---

## Menjalankan Test

Test pakai database terpisah (`revoshop_test`) yang tabelnya dibuat dan dihapus otomatis tiap test. Database asli nggak akan tersentuh. Fixture-nya bahkan menolak jalan kalau nama database yang dipakai nggak mengandung kata `test`.

```bash
pytest -v
```

Test mencakup registrasi dan login, CRUD produk beserta validasinya, penjaga hapus produk, CRUD kategori, pembuatan order (stok berkurang dan rollback kalau gagal), serta ambil dan hapus order.

---

## Screenshot

### Postman

**GET** (daftar produk dari database)

![GET /products](docs/GET-products.jpeg)

**GET** (kategori beserta produknya)

![GET /categories/1](docs/GET-categories-1.jpeg)

**GET** (order lengkap dengan item dan detail produk)

![GET /orders/9](docs/GET-orders-9.jpeg)

**POST** (daftar user)

![POST /users](docs/POST-users.jpeg)

**POST** (login)

![POST /auth/login](docs/POST-auth-login.jpeg)

**POST** (bikin kategori)

![POST /categories](docs/POST-categories.jpeg)

**POST** (bikin produk)

![POST /products](docs/POST-products.jpeg)

**POST** (bikin order)

![POST /orders](docs/POST-orders.jpeg)

**PUT** (update sebagian field produk)

![PUT /products/9](docs/PUT-products-9.jpeg)

**PUT** (update kategori)

![PUT /categories/5](docs/PUT-categories-5.jpeg)

**DELETE** (penjaga hapus: produk yang masih ada di order ditolak, 400)

![DELETE /products/1](docs/DELETE-products-1.jpeg)

**DELETE** (produk tanpa order berhasil dihapus)

![DELETE /products/9](docs/DELETE-products-9.jpeg)

**DELETE** (hapus kategori)

![DELETE /categories/5](docs/DELETE-categories-5.jpeg)

### pgAdmin

**Tabel di database lokal**

![pgAdmin tabel](docs/pgAdmin-tabel.jpeg)

**Kolom `role` ditambah ke `users` tanpa ngerusak data lama**

![pgAdmin users role](docs/pgAdmin-users-role.jpeg)

**`order_items`: satu order terhubung ke beberapa produk (many-to-many)**

![pgAdmin order_items](docs/pgAdmin-order_items.jpeg)

### Migrasi dan test

**`flask db current`: migrasi sudah terpasang sampai head**

![flask db current](docs/flask-db-current.jpeg)

**`pytest -v`: semua test lulus**

![pytest passed](docs/pytest-v-passed.jpeg)

---

## Pembuat

YOHANES SALVATORIS NOSTRI - Project RevoShop - RevoU
