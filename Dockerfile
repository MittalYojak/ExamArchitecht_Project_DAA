FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt "psycopg[binary]>=3.2,<4"
COPY backend backend
COPY web web
COPY experiments/results.json experiments/results.json
COPY manage.py .
RUN useradd --create-home app && mkdir -p state && chown app:app state
USER app
EXPOSE 8000
CMD ["python","-m","uvicorn","backend.main:app","--host","0.0.0.0","--port","8000","--workers","1"]
