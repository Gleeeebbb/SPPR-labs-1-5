from openmeteo_data import fetch_history


def seasonal_norms(city):
    """берёт архив, группирует по сезону, считает среднюю температуру и ветер.""" 
    
    df = fetch_history(city)
    # Группируем архив по сезонам и считаем среднее по каждому
    grouped = df.groupby("season").agg(
        temp=("temp_mean", "mean"), #сред темп
        wind=("wind_mean", "mean"), #сред ветер
    ).round(1)
    return grouped.to_dict(orient="index")


def build_norms_table(cities):
    """Для каждого города и каждого сезона добавляет строку
    {city, season, temp_norm, wind_norm}.
    Из этого списка строится DataFrame и печатается таблица норм."""
    
    table = []
    for city in cities:
        for season, v in seasonal_norms(city).items():
            table.append({
                "city": city, "season": season,
                "temp_norm": v["temp"], "wind_norm": v["wind"],
            })
    return table
