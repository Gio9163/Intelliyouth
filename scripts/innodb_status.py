import pymysql
conn = pymysql.connect(host='127.0.0.1', user='root', password='', database='intelliyouth_db1')
cur = conn.cursor()
cur.execute('SHOW ENGINE INNODB STATUS')
row = cur.fetchone()
if row:
    print(row[2])
else:
    print('No status')
cur.close()
conn.close()
