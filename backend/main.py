from fastapi import FastAPI
import requests, sqlite3, time, os
from fastapi.middleware.cors import CORSMiddleware


API_KEY = os.getenv("WEATHER_API_KEY")
TTL = 900  # 15 דקות

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # לפרויקט לימודי זה בסדר
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# חיבור ל-SQLite
conn = sqlite3.connect("/db/weather.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute(
    """
    CREATE TABLE IF NOT EXISTS weather_cache (
        city TEXT PRIMARY KEY,
        temperature REAL,
        description TEXT,
        timestamp INTEGER
    )
    """
)
conn.commit()


@app.get("/weather")
def get_weather(city: str):
    now = int(time.time())

    # בדיקה ב-cache
    cursor.execute(
        "SELECT temperature, description, timestamp FROM weather_cache WHERE city=?",
        (city,)
    )
    row = cursor.fetchone()

    if row and now - row[2] < TTL:
        return {"city": city, "temp": row[0], "desc": row[1], "source": "cache"}

    # שליפת נתונים מה-API
    url = f"http://api.weatherapi.com/v1/current.json?key={API_KEY}&q={city}&aqi=no"
    data = requests.get(url).json()

    temp = data["current"]["temp_c"]
    desc = data["current"]["condition"]["text"]

    # שמירה ב-cache
    cursor.execute(
        "REPLACE INTO weather_cache VALUES (?, ?, ?, ?)",
        (city, temp, desc, now)
    )
    conn.commit()

    return {"city": city, "temp": temp, "desc": desc, "source": "api"}

