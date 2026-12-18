"""отправка http запроса и обработка ошибок сети."""
import logging
import requests 

"Функция принимает 2 аргумента, вопрос и словарь с настройками json"
def ask(question, cfg):
    
    log = logging.getLogger("wolfram") #Логируем при каждом запросе "Что запрашваем"
    # Параметры GET-запроса: вопрос, наш ключ, формат ответа
    params = {"input": question, "appid": cfg["appid"], "output": "json"}

    try:
        log.info("HTTP GET %s | input=%r", cfg["base_url"], question) #логируем ссылку и текст запроса, уровень инфо
        resp = requests.get(cfg["base_url"], params=params, timeout=cfg["timeout_sec"]) # делаем гет запрос к апи, 
        # передаем параметры и таймаут. 

        resp.raise_for_status()  # если ошибка 4хх или 5хх выдает ошибку и пишет в лог 
        data = resp.json()       # текст ответа парсим Python-словарь как json 

        # Сетевые ошибки 
    except requests.RequestException as exc:
        log.error("Сбой сети/API для запроса %r: %s", question, exc)
        return None
    except ValueError:
        log.error("Ответ не является JSON для запроса %r", question)
        return None

    result = data.get("queryresult", {})  # Достаем вложенный объект queryresult из ответа  
    if not result.get("success", False):  # success=false -> ответа в базе нет
        log.warning("Wolfram не смог ответить на запрос %r", question)
    return result
