FROM python:3.12.7-slim
RUN useradd -m appuser
WORKDIR /srv
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY main.py .
USER appuser
EXPOSE 3000
CMD ["gunicorn", "-b", "0.0.0.0:3000", "main:app"]
