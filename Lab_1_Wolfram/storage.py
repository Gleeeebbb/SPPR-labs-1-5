"""Сохранение результатов: полные JSON-ответы и итоговый текстовый файл."""
import json    
import logging  
import os       


def prepare_dir(path):
    """Создаёт папку для результатов (если есть, не создаем)."""
    os.makedirs(path, exist_ok=True)
    return path


def save_raw_json(queryresult, out_dir, index):
    """Сохраняет полный ответ API в отдельный файл raw_XX.json"""
    path = os.path.join(out_dir, f"raw_{index:02d}.json")  
    with open(path, "w", encoding="utf-8") as f: 
        # indent=2 —  отступы; ensure_ascii=False — кириллица как есть
        json.dump(queryresult, f, ensure_ascii=False, indent=2)
    return path


def append_summary(lines, out_dir):
    """Записывает сводный читаемый отчёт по всем запросам в summary.txt."""
    path = os.path.join(out_dir, "summary.txt")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n\n".join(lines))  # блоки ответов разделяем пустой строкой
    logging.getLogger("wolfram").info("Сводный отчёт записан: %s", path)
    return path
