FROM python:3.11-slim
WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    g++ \
    python3-dev \
    cron \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --timeout 300 -r requirements.txt

# Создаем cron задачи напрямую в crontab
RUN (crontab -l 2>/dev/null; echo "0 9 * * * cd /app && python main.py >> /app/logs/cron.log 2>&1") | crontab -
RUN (crontab -l 2>/dev/null; echo "0 */6 * * * cd /app && python main.py >> /app/logs/cron.log 2>&1") | crontab -

# Создаем лог файл
RUN mkdir -p /app/logs && touch /app/logs/cron.log

COPY . .

# Запускаем cron и приложение
CMD ["sh", "-c", "cron && python main.py"]
