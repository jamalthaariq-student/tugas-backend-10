# 🌱 MyTani RESTful API Backend (Hybrid SQL & NoSQL Architecture)


## 📌 1. Ringkasan Proyek & Arsitektur Sistem

**MyTani Backend** adalah layanan RESTful API manajemen pertanian yang dibangun menggunakan **Python Flask** dengan pendekatan **Layered Architecture & Separation of Concerns (SoC)** serta pola **Polyglot Persistence (Hybrid Database)**:

1. **MySQL 8.0 + Flask-SQLAlchemy (Pertemuan 7):** Menyimpan *Master Data* relasional yang ketat (`users`, `lands`, `plants`) serta mendukung **Transaksi Atomik (ACID)** (`flush()`, `commit()`, `rollback()`).

2. **MongoDB 8.0 + PyMongo (Pertemuan 9):** Berjalan berdampingan secara *non-invasive* untuk menyimpan **Audit Trail / Log Aktivitas CRUD otomatis** (`activity_logs`), pencatatan log/perawatan tanaman fleksibel, serta log galat sistem (`error_logs`).

3. **Marshmallow Schema Validation, Global Error Handling & Logging (Pertemuan 10):** Lapisan pertahanan pertama (*OWASP Defense-in-Depth*) menggunakan validasi skema deklaratif (`HTTP 422`), penanganan galat terpusat (`HTTP 400, 404, 405, 500`) berformat JSON seragam, serta perekaman jejak error (*traceback*) ke berkas `logs/app_error.log` dan MongoDB.

## 📂 2. Struktur Direktori Proyek

```
praktek-backend-9/
├── app/
│   ├── __init__.py                 # Application Factory, Inisialisasi MySQL, MongoDB, Logging & Error Handlers
│   ├── config.py                   # Konfigurasi URI MySQL (PyMySQL) & MongoDB
│   ├── extensions.py               # Singleton Koneksi MongoDB (Non-Blocking & Health Check)
│   ├── models/                     # Layer 1: ORM Entities (MySQL)
│   │   ├── __init__.py
│   │   ├── user_model.py
│   │   ├── land_model.py
│   │   └── plant_model.py
│   ├── schemas/                    # [BARU - Pertemuan 10] Deklaratif Marshmallow Validation Schemas
│   │   ├── __init__.py
│   │   ├── user_schema.py          # UserRegisterSchema, UserUpdateSchema, & Custom @validates
│   │   └── mytani_schema.py        # Skema Validasi Lahan, Tanaman (Atomic/Regular), & MongoDB Logs
│   ├── repositories/               # Layer 2: Data Access Layer (SQLAlchemy Queries)
│   │   ├── user_repository.py
│   │   ├── land_repository.py
│   │   └── plant_repository.py
│   ├── services/                   # Layer 3: Business Logic & ACID Atomic Transactions
│   │   ├── user_service.py
│   │   ├── land_service.py
│   │   └── plant_service.py
│   ├── routes/                     # Layer 4: Presentation Layer (REST Endpoints)
│   │   ├── user_routes.py
│   │   ├── land_routes.py
│   │   ├── plant_routes.py         # Endpoint MySQL + Validasi Skema Marshmallow
│   │   ├── mongo_log_routes.py     # [Pertemuan 9 & 10] CRUD MongoDB + Validasi Skema
│   │   └── validation_routes.py    # [BARU - Pertemuan 10] Endpoint Demo Validasi & Simulasi 500
│   └── utils/
│       ├── response_helper.py      # Standarisasi JSON Envelope (JSend: success, fail, error)
│       ├── activity_logger.py      # [Pertemuan 9] Hook after_request Audit Log Otomatis ke MongoDB
│       └── error_handlers.py       # [BARU - Pertemuan 10] Global Error Handler (400, 404, 405, 500)
├── logs/                           # [OTOMATIS] Penyimpanan berkas log sistem
│   └── app_error.log
├── requirements.txt                # Daftar pustaka Python (Flask, SQLAlchemy, PyMySQL, PyMongo, Marshmallow)
└── run.py                          # Entry point server Flask

```

## ⚙️ 3. Instalasi & Menjalankan Aplikasi

### A. Persiapan Database (Container Podman / Docker)

Pastikan layanan **MySQL** (port `3306`) dan **MongoDB** (port `27017`) aktif:

```
# Menjalankan container MongoDB 8.0
podman run -d --name mongodb-mytani -p 27017:27017 \
  -e MONGO_INITDB_ROOT_USERNAME=admin \
  -e MONGO_INITDB_ROOT_PASSWORD=secret \
  docker.io/library/mongo:8.0

```

### B. Instalasi Dependensi & Menjalankan Server

```
# 1. Aktifkan virtual environment
source venv/bin/activate

# 2. Instal seluruh pustaka (termasuk marshmallow & pymongo)
pip install -r requirements.txt

# 3. Jalankan server Flask
python run.py

```

Server akan berjalan pada `http://127.0.0.1:5000` dan otomatis membuat direktori `logs/app_error.log` serta tabel MySQL.

## ✨ 4. Fitur Utama Pertemuan 9 & Pertemuan 10

### 1. Integrasi Hybrid Database (MySQL + MongoDB)

* **Pola Non-Invasive (`extensions.py` & `activity_logger.py`):** Setiap operasi tulis (`POST`, `PUT`, `DELETE`) pada rute MySQL otomatis dicatat sebagai riwayat aktivitas ke koleksi `activity_logs` di MongoDB melalui *hook* `app.after_request`, lengkap dengan sensor field sensitif (`password`, `token` $\rightarrow$ `***`).

* **Circuit Breaker / Cooldown:** Apabila server MongoDB mati, API utama berbasis MySQL tetap berjalan normal tanpa mengalami kegagalan atau keterlambatan (*timeout*).

### 2. Validasi Skema Deklaratif dengan Marshmallow (`app/schemas/`)

* **`unknown = EXCLUDE`:** Mencegah celah keamanan *Mass Assignment* dengan mengabaikan field asing di luar skema.

* **`load_only=True`:** Memastikan field sensitif seperti `password` divalidasi saat input (`.load()`), tetapi otomatis disembunyikan saat serialisasi respons (`.dump()`).

* **Custom Validator (`@validates`):** Menolak penggunaan nama terlarang sistem (`admin`, `root`, `superuser`, `system`) pada `username`, serta menolak nama tanaman yang hanya berupa angka.

* **Pemisahan Status HTTP `400` vs `422`:**

  * `400 Bad Request`: Sintaksis JSON rusak atau header bukan `application/json` (ditangani aman via `request.get_json(silent=True)`).

  * `422 Unprocessable Entity`: Sintaksis JSON valid, tetapi isi field melanggar aturan tipe data, panjang karakter, atau rentang nilai.

### 3. Global Error Handling & Dual Error Logging (`app/utils/error_handlers.py`)

* Menangkap seluruh pengecualian HTTP (`400`, `404`, `405`) dan pengecualian tak terduga (`500`) di semua *Blueprint* agar selalu mengembalikan respons **JSON seragam** (bukan halaman HTML bawaan Werkzeug/Flask).

* **Pencegahan Information Exposure:** Ketika terjadi `HTTP 500`, detail *stack trace* disembunyikan dari respons klien dan dicatat secara internal ke:

  1. Berkas lokal **`logs/app_error.log`** melalui `logger.exception(...)`.

  2. Koleksi MongoDB **`error_logs`** untuk memudahkan pemantauan terpusat.

## 🔌 5. Daftar Endpoint API Baru (Pertemuan 9 & 10)

| Modul | Method | Endpoint | Deskripsi | 
| ----- | ----- | ----- | ----- | 
| **MongoDB Logs** | `GET` | `/api/v1/logs/health` | Mengecek status koneksi server MongoDB (`ping`). | 
| **MongoDB Logs** | `GET` | `/api/v1/logs` | Mengambil maksimal 20 riwayat aktivitas terbaru dari MongoDB. | 
| **MongoDB Logs** | `GET` | `/api/v1/logs/<log_id>` | Mengambil detail dokumen log berdasarkan `ObjectId` (24 karakter hex). | 
| **MongoDB Logs** | `POST` | `/api/v1/logs` | Menyimpan dokumen log/catatan dinamis manual ke MongoDB (tervalidasi Marshmallow). | 
| **MongoDB Logs** | `PUT` | `/api/v1/logs/<log_id>` | Memperbarui field dokumen log menggunakan operator `$set`. | 
| **MongoDB Logs** | `DELETE` | `/api/v1/logs/<log_id>` | Menghapus dokumen log dari MongoDB berdasarkan `ObjectId`. | 
| **Validasi & Error** | `POST` | `/api/v1/auth-val/register` | Endpoint pengujian validasi skema `UserRegisterSchema` (`201` / `400` / `422`). | 
| **Validasi & Error** | `GET` | `/api/v1/auth-val/trigger-500-demo` | Simulasi galat internal (`ZeroDivisionError`) untuk menguji Global Handler `500` & Error Log. | 

## 🧪 6. Dokumentasi Pengujian (Positive & Negative Testing)

### Tabel Skenario Pengujian Postman

| No | Skenario Pengujian | Method & Endpoint | Payload / Kondisi Uji | Expected Status & Hasil | Bukti Screenshot | 
| ----- | ----- | ----- | ----- | ----- | ----- | 
| **1** | **Health Check MongoDB** | `GET /api/v1/logs/health` | Tanpa body | `200 OK` — Menampilkan status koneksi MongoDB aktif (`db_backend_mytani`). | `` | 
| **2** | **Validasi Kasus Positif** | `POST /api/v1/auth-val/register` | `{"username": "jamal_tani", "email": "jamal@stikom.ac.id", "password": "Password123", "age": 21}` | `201 Created` — `role` otomatis `"Petani"`, field `password` tersembunyi (`load_only`). | `` | 
| **3** | **Negative Test: Multi-Field Validation Error** | `POST /api/v1/auth-val/register` | `{"username": "ab", "email": "bukan-email", "password": "123", "age": 12}` | `422 Unprocessable Entity` — Objek `errors` merinci pesan kesalahan pada setiap field. | `` | 
| **4** | **Negative Test: Custom Validator (`@validates`)** | `POST /api/v1/auth-val/register` | `{"username": "admin", "email": "admin@stikom.ac.id", "password": "Password123"}` | `422 Unprocessable Entity` — Ditolak karena username `"admin"` dilindungi sistem. | `` | 
| **5** | **Negative Test: Validasi Lintas Modul (MySQL)** | `POST /api/v1/plants` | `{"plant_name": "12345", "plant_type": "Sayur", "quantity": -5, "land_id": 1}` | `422 Unprocessable Entity` — Ditolak skema `PlantCreateSchema` sebelum menyentuh MySQL. | `` | 
| **6** | **Negative Test: Sintaksis JSON Rusak** | `POST /api/v1/plants` | Raw JSON cacat: `{"plant_name": "Melon",` | `400 Bad Request` — Mengembalikan JSON rapi (bukan HTML bawaan Werkzeug). | `` | 
| **7** | **Negative Test: URI & Method Salah** | `GET /api/v1/tidak-ada` & `DELETE /api/v1/auth-val/register` | Akses rute tidak terdaftar / metode HTTP salah | `404 Not Found` & `405 Method Not Allowed` — Mengembalikan JSON seragam dari Global Error Handler. | `` | 
| **8** | **Simulasi Global 500 & System Error Logging** | `GET /api/v1/auth-val/trigger-500-demo` | Tanpa body | `500 Internal Server Error` — Klien mendapat pesan aman tanpa *stack trace*; detail error tercatat di `logs/app_error.log` dan MongoDB `error_logs`. | `` | 


```