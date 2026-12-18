import glob
import os

import pandas as pd

from config import CITIES, PLOTS_DIR
from openmeteo_data import fetch_current
from analysis import analyze_city
from seasonal_norms import build_norms_table
import plots


def main():
    """Главная функция: нормы -> анализ каждого города -> графики и отчёт."""
    print("=" * 70)
    print("Нечёткая экспертная система анализа погоды (Мамдани)")
    print("=" * 70)

    # --- 1. Сезонные нормы из архива (таблица город x сезон) ---
    norms_df = pd.DataFrame(build_norms_table(CITIES.keys())) # возвращает список словарей из конфига
    print("\nКлиматические нормы (архив Open-Meteo):")
    #строки = города, столбцы = сезоны, значения = temp_norm
    print(norms_df.pivot(index="city", columns="season",
                         values="temp_norm").to_string())

    # --- 2. Анализ текущей погоды по каждому городу ---
    results = []
    for city in CITIES:
        print(f"\n>>> {city}: получаю текущую погоду...")
        current = fetch_current(city)
        row = analyze_city(current)
        results.append(row)

        # Печать промежуточных результатов по городу
        print(f"    сезон: {row['season']}, норма: {row['temp_norm']}°C")
        print(f"    сейчас: {row['temp_now']}°C, влажность {row['humidity']}%, "
              f"ветер {row['wind']} м/с")
        print(f"    отклонение от нормы: {row['delta']}°C, аномалия: {row['anomaly']}")
        print(f"    индекс комфорта: {row['comfort']}/100 ({row['comfort_word']})")
        print(f"    рекомендация: {row['recommendation']}")
        # Графики по городу:
        plots.plot_membership(row["temp_norm"], city, row["season"])
        plots.plot_seasonal_profiles(city)

    if results:
        _clean_stale_plots(results[0]["season"])

    # --- 3. Общие графики и таблица результатов ---
    plots.plot_current_vs_norm(results)
    plots.plot_comfort(results)

    df = pd.DataFrame(results)
    df.to_csv("results.csv", index=False, encoding="utf-8-sig")
    print("\n" + "=" * 70)
    print(df[["city", "season", "temp_now", "temp_norm", "delta",
              "comfort", "anomaly"]].to_string(index=False))
    print("\nГотово: графики в папке plots/, таблица — results.csv")


if __name__ == "__main__":
    main()
