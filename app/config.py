import os

class Config:
    # URL Koneksi MySQL via Driver PyMySQL ke database db_mytani_backend
    SQLALCHEMY_DATABASE_URI = os.getenv(
        'DATABASE_URL',
        'mysql+pymysql://root:admin@localhost:3306/db_mytani_backend'
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    # SECRET_KEY = os.getenv('SECRET_KEY', 'mytani-secret-key-uts-2026')

    # Konfigurasi NoSQL MongoDB (Pertemuan 9)
    # authSource=admin dipakai karena user admin MongoDB dibuat di database admin.
    MONGO_URI = os.getenv(
        'MONGO_URI',
        'mongodb://admin:secret@localhost:27017/?authSource=admin'
    )
    MONGO_DB_NAME = os.getenv('MONGO_DB_NAME', 'db_backend_mytani')
    MONGO_TIMEOUT_MS = int(os.getenv('MONGO_TIMEOUT_MS', '5000'))