
# 📊 Анализатор логов веб-сервера

Простой, но мощный инструмент для анализа JSON-логов веб-сервера. Поддерживает фильтрацию по дате и генерацию отчетов по среднему времени ответа и User-Agent.

---

## 🚀 Возможности

- Чтение логов из одного или нескольких файлов
- Поддержка JSON-формата логов с полями:
  - `url` — запрашиваемый эндпоинт
  - `response_time` — время ответа в секундах
  - `timestamp` или `@timestamp` — временная метка
  - `http_user_agent` — (опционально) браузер/клиент
- Фильтрация по дате (`YYYY-MM-DD`)
- Генерация отчетов:
  - `average` — среднее время ответа по эндпоинтам
  - `user_agents` — статистика по User-Agent
- Удобный табличный вывод с помощью `tabulate`

---
## 📊 Пример отчета

![Отчет по среднему времени ответа](images/report-example.png)


## 🛠 Установка

pip install -r requirements.txt



```bash


▶️ Запуск
Основной запуск
python main.py --file test1.log --report average

Статистика по User-Agent:
python main.py --file test1.log --report user_agents

Фильтрация по дате:
python main.py --file test1.log --report average --date 2025-01-01

Несколько файлов:
python main.py --file test1.log test2.log --report user_agents