import pymysql
conn = pymysql.connect(host='127.0.0.1', user='root', password='', database='intelliyouth_db1')
cur = conn.cursor()
tables = ['programs','program_applications','youth_profiles','auth_user']
for t in tables:
    print('\nTable:', t)
    cur.execute("SELECT COLUMN_NAME, COLUMN_TYPE, COLUMN_KEY, EXTRA, COLUMN_DEFAULT, IS_NULLABLE FROM information_schema.COLUMNS WHERE table_schema=%s AND table_name=%s ORDER BY ORDINAL_POSITION", ('intelliyouth_db1', t))
    for r in cur.fetchall():
        print(' ', r)
cur.close()
conn.close()
