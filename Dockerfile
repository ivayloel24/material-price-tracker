# Use official Python runtime as base image
FROM python:3.11-slim

# Set working directory in container
WORKDIR /app

# Copy requirements first (for better caching)
COPY requirements_cloud.txt requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY commodity_tracker.py .
COPY app.py .
COPY commodity_tracker_web.html .
COPY api_integration_examples.py .

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV PORT=8080

# Expose port
EXPOSE 8080

# Run the application with gunicorn
CMD exec gunicorn --bind :$PORT --workers 1 --threads 8 --timeout 0 app:app
