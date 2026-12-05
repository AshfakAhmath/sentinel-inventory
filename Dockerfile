FROM python:3.13-slim-bookworm

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONPATH=/app \
    HOME=/home/sentinel \
    SENTINEL_DEMO_DATA_DIR=/var/lib/sentinel-demo

WORKDIR /app

COPY requirements.txt ./
RUN python -m pip install --no-cache-dir -r requirements.txt \
    && useradd --uid 10001 --create-home sentinel \
    && install -d -o sentinel -g sentinel /var/lib/sentinel-demo

COPY .streamlit/config.toml .streamlit/config.toml
COPY sentinel/*.py sentinel/
COPY app.py ./

USER sentinel
EXPOSE 8501

CMD ["sh", "-c", "python -m sentinel.demo_workspace check-volume && exec python -m streamlit run app.py --server.address=0.0.0.0 --server.port=8501 --server.headless=true"]
