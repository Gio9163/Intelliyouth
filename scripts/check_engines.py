import pymysql
conn = pymysql.connect(host='127.0.0.1', user='root', password='', database='intelliyouth_db1')
cur = conn.cursor()
tables = ['programs','ai_models','auth_user','youth_profiles']
for t in tables:
    cur.execute('SELECT ENGINE FROM information_schema.tables WHERE table_schema=%s AND table_name=%s', ('intelliyouth_db1', t))
    r = cur.fetchone()
    print(t, '=>', r[0] if r else 'MISSING')
cur.close()
conn.close()
