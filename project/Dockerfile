FROM python:3.14
LABEL authors="kirillaglov"

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY main.py .
COPY candles.py .

ENTRYPOINT ["python", "main.py"]

