FROM python:3.13-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY templates/ templates/
COPY static/ static/
COPY app.py app.py

EXPOSE 5000
RUN useradd -m queue
USER queue

CMD ["flask", "run", "--host=0.0.0.0"]