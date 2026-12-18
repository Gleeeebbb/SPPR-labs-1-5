import logging 
import sys     

import settings
import queries
import api_client
import parser
import storage

# лог пишется в консоль с указанием времени
logging.basicConfig(level=logging.INFO,
                    format="%(asctime)s [%(levelname)s] %(message)s")
log = logging.getLogger("wolfram")


def main():
    """Главная функция: по очереди выполняет все запросы и сохраняет результаты."""
    cfg = settings.load_config()  # читаем настройки и ключ

    out_dir = storage.prepare_dir(cfg["output_dir"])  # создаем папка output
    log.info("Запросов к выполнению: %d", len(queries.ALL_QUERIES)) #Записываем лог о старте

    summary_lines = []  # тексты ответов в список записываем 

    # enumerate(1) — i = Задаем нумирацию, делаем пару (номер, элемент)
    for i, (qtype, question) in enumerate(queries.ALL_QUERIES, start=1):
        log.info("--- Запрос %d/%d: %s", i, len(queries.ALL_QUERIES), qtype) #Логируем о текущем запросе

        result = api_client.ask(question, cfg)      # 1) спрашиваем API (вопрос и настройки наши)
        answer = parser.format_answer(result)       # 2) делаем читаемый текст
        storage.save_raw_json(result, out_dir, i)   # 3) сохраняем полный JSON

        #Формирование блока для отчета
        block = f"Запрос №{i}\nТип: {qtype}\nЗапрос: {question}\nОтвет:\n{answer}"
        summary_lines.append(block) # Копим рузультаты и выводим их
        print("\n" + block + "\n")

    storage.append_summary(summary_lines, out_dir)  # сохраняем итоговый summary.txt и выводим 
    log.info("Готово. Результаты в папке %s", out_dir)



if __name__ == "__main__":
    main()
