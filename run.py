import requests
from config import API
import psycopg2
from psycopg2 import Error as Psycopg2Error
from psycopg2.errors import UniqueViolation, OperationalError

print("Подключение к БД")
conn=psycopg2.connect(
    database="Aviasales",
    host="localhost",
    user="postgres",
    password="12345",
    port="5432"
)

cur=conn.cursor()

headers = {
    "X-Access-Token": API
}
params={
    "currency":"rub",
    "origin":"MOW",
    "destination":"LED",
    "period_type":"year",
    "sorting":"price",
    "token":API,
    "page":1
}
response=requests.get(f"http://api.travelpayouts.com/aviasales/v3/get_latest_prices",params=params,headers=headers)
if response.status_code != 200:
    print(f"Неудача в запросе: {response.json()}")
    exit(0)


data=response.json()
if not data.get("data"):
    print("Нет данных для обработки")
    exit(0)
print(data)
try:
    travels=[info for info in data.get('data')]
    for travel in travels:
        mesto_otprav=travel.get('origin')
        mesto_prib=travel.get('destination')
        cost=travel.get('value')
        site=travel.get('gate')
        clas=travel.get('trip_class')
        long=travel.get('distance')
        duration=travel.get('duration')
        date=travel.get('depart_date')

        try:
            cur.execute("""
                        INSERT INTO travels(origin,destination,price,gate,clas,distance,duration,chislo)
                        VALUES(%s,%s,%s,%s,%s,%s,%s,%s)
            """,(mesto_otprav,mesto_prib,cost,site,clas,long,duration,date))
            print("Успешно добавлено в БД!")
            conn.commit()
        except UniqueViolation:
            print("⚠️ Билет уже существует (дубликат)")
            conn.rollback()

        except OperationalError as e:
            print(f"🔌 Проблема с подключением к БД: {e}")
            conn.rollback()

        except Psycopg2Error as e:
            print(f"📊 Другая ошибка PostgreSQL: {e}")
            conn.rollback()

        except Exception as e:
            print(f"💥 Непредвиденная ошибка: {e}")
            conn.rollback()
finally:
    cur.close()
    conn.close()




