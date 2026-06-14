FROM python:3.12-slim

WORKDIR /app

# Install dependencies first to leverage Docker layer caching.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the application code and seed data.
COPY app.py .
COPY rsvps.json .

EXPOSE 5000

# Run with gunicorn (a production WSGI server) rather than Flask's dev server.
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "app:app"]
