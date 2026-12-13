FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY backend backend
COPY frontend frontend
COPY data/model.json data/evidence.json data/
ENV PORT=8000
EXPOSE 8000
CMD ["sh","-c","waitress-serve --listen=0.0.0.0:${PORT} backend.app:app"]
