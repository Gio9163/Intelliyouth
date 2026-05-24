import os
import sys
try:
    import pymysql
except Exception as e:
    print('pymysql is required but not installed:', e)
    sys.exit(2)

DB_NAME = os.environ.get('INTELLIYOUTH_DB_NAME', 'intelliyouth_dev')
DB_USER = os.environ.get('INTELLIYOUTH_DB_USER', 'root')
DB_PASS = os.environ.get('INTELLIYOUTH_DB_PASSWORD', '')
DB_HOST = os.environ.get('INTELLIYOUTH_DB_HOST', '127.0.0.1')
DB_PORT = int(os.environ.get('INTELLIYOUTH_DB_PORT', '3306'))

print(f"Creating database '{DB_NAME}' on {DB_HOST}:{DB_PORT} as {DB_USER}")

try:
    conn = pymysql.connect(host=DB_HOST, port=DB_PORT, user=DB_USER, password=DB_PASS)
    conn.autocommit(True)
    cur = conn.cursor()
    cur.execute(f"CREATE DATABASE IF NOT EXISTS `{DB_NAME}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;")
    print('Database created or already exists:', DB_NAME)
    cur.close()
    conn.close()
except Exception as exc:
    print('Failed to create database:', exc)
    sys.exit(1)
