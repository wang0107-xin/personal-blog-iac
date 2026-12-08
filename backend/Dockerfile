FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    FLASK_APP=app.py

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt gunicorn \
    && addgroup --system app \
    && adduser --system --ingroup app --home /app app

COPY . .

RUN chown -R app:app /app

USER app

EXPOSE 5000

# 数据库初始化由一次性 Kubernetes Job 完成，避免多副本启动时竞争建表。
# 默认单 worker：当前 Prometheus 计数器尚未使用多进程聚合。
CMD ["gunicorn", "-w", "1", "-b", "0.0.0.0:5000", "--access-logfile", "-", "app:app"]
