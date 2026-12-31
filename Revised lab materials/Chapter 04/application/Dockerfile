FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir \
    -r requirements.txt

RUN groupadd --system labuser \
    && useradd --system \
       --gid labuser labuser

COPY --chown=labuser:labuser \
    common.py app.py worker.py ./

USER labuser

EXPOSE 8000

CMD ["gunicorn", \
     "--bind", "0.0.0.0:8000", \
     "--workers", "2", \
     "--timeout", "30", \
     "--error-logfile", "-", \
     "app:app"]
