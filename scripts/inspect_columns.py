import pymysql
conn = pymysql.connect(host='127.0.0.1', user='root', password='', database='intelliyouth_db1')
cur = conn.cursor()
tables = ['programs','ai_models','youth_profiles','individual_recommendations','auth_user']
for t in tables:
    cur.execute("SELECT COLUMN_NAME, COLUMN_TYPE FROM information_schema.COLUMNS WHERE table_schema=%s AND table_name=%s", ('intelliyouth_db1', t))
    rows = cur.fetchall()
    print('\nTable:', t)
    if not rows:
        print('  MISSING')
        continue
    for r in rows:
        if r[0] in ('id','program_id','ai_model_id','created_by_id','youth_id'):
            print(' ', r)
cur.close()
conn.close()
