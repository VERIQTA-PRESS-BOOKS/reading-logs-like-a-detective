FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1

WORKDIR /app

RUN groupadd --gid 10001 labuser \
    && useradd --uid 10001 \
       --gid 10001 \
       --no-create-home labuser \
    && mkdir -p /var/lib/orders \
    && chown 10001:10001 /var/lib/orders

COPY server.py /app/server.py

USER 10001:10001

EXPOSE 8000

ENTRYPOINT ["python", "/app/server.py"]