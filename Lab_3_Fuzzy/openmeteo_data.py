"""Получение погоды из Open-Meteo API (ключ не требуется)."""
import os
import datetime as dt
import pandas as pd
import requests

from config import CITIES, HISTORY_YEARS, SEASON_BY_MONTH, DATA_DIR

FORECAST_URL = "https://api.open-meteo.com/v1/forecast"          # текущая погода
ARCHIVE_URL = "https://archive-api.open-meteo.com/v1/archive"    # многолетний архив


def fetch_current(city):
    #Текущая погода: берем из апи три велеичины: темп воздуха, вланость, скорость ветра
    p = CITIES[city]
    params = {
        "latitude": p["lat"],
        "longitude": p["lon"],
        "current": "temperature_2m,relative_humidity_2m,wind_speed_10m",
        "wind_speed_unit": "ms",
        "timezone": "auto",
    }
    r = requests.get(FORECAST_URL, params=params, timeout=20) # делаем запрос, ждём до 20 с
    r.raise_for_status()
    cur = r.json()["current"]
    # возвращаем словарь: город, темп, влажность, скорость ветра, номер месяц
    return {
        "city": city,
        "temp": float(cur["temperature_2m"]),
        "humidity": float(cur["relative_humidity_2m"]),
        "wind": float(cur["wind_speed_10m"]),
        "month": dt.datetime.now().month,
    }


def fetch_history(city):
    """Дневной архив погоды за годы.

    Колонки: date, temp_mean, wind_mean, season.
    Архив кэшируется в data/history_Город.csv — при повторном запуске
    скачивание не нужно, читаем файл.
    """
    path = os.path.join(DATA_DIR, f"history_{city}.csv") # сохраняем кеш
    if os.path.exists(path):       # кэш есть -> просто читаем, не дергаем апи 
        return pd.read_csv(path, parse_dates=["date"])

    # Кэша нет -> скачиваем архив из API
    p = CITIES[city] # получаем координаты из конфига
    y0, y1 = HISTORY_YEARS # годы
    params = {
        "latitude": p["lat"], 
        "longitude": p["lon"],
        "start_date": f"{y0}-01-01", #период задаем
        "end_date": f"{y1}-12-31",
        "daily": "temperature_2m_mean,wind_speed_10m_mean", #  просим : среднюю темп за день, средняя скорость ветра за день 
        "wind_speed_unit": "ms", #Ветер в м\с
        "timezone": "auto", 
    }
    r = requests.get(ARCHIVE_URL, params=params, timeout=60) #делаем запросы через 60с
    r.raise_for_status() # если ошибка HTTP — падаем с исключением
    d = r.json()["daily"]  # блок дневных рядов из ответа

    # Собираем таблицу и добавляем колонку сезона по месяцу
    df = pd.DataFrame({
        "date": pd.to_datetime(d["time"]),
        "temp_mean": d["temperature_2m_mean"], # средняя t за день
        "wind_mean": d["wind_speed_10m_mean"], # средний ветер за день
    })
    df["season"] = df["date"].dt.month.map(SEASON_BY_MONTH) # Из даты берём месяц и ставим время года по конфигу

    # сохраняем кеш
    os.makedirs(DATA_DIR, exist_ok=True)  # папка data/, если нет
    df.to_csv(path, index=False)  # пишем CSV без лишнего индекса
    return df
