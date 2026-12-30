# Một image cho cả backend, worker, gateway và monitor
FROM python:3.13-slim-bookworm

RUN apt-get update && apt-get install -y --no-install-recommends libmagic1 && rm -rf /var/lib/apt/lists/* \
    && groupadd --gid 10001 app && useradd --uid 10001 --gid app --no-create-home --home-dir /data app \
    && install -d -o app -g app /data /state

COPY requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt

COPY --chmod=a+rX *.py /app/
COPY --chmod=a+rX engines /app/engines
COPY --chmod=a+rX rules /app/rules
COPY --chmod=a+rX static /app/static
COPY --chmod=a+rX templates /app/templates
COPY --chmod=a+rX tools /app/tools
RUN python -m compileall -q /app

ENV PYTHONPATH=/app PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 TZ=UTC
# Mã nguồn chỉ đọc trong /app. Mọi file sinh ra (uploads, reports, quarantine) nằm trong volume /data
WORKDIR /data
USER app

CMD ["gunicorn", "--config", "/app/gunicorn.conf.py", "server:app"]
