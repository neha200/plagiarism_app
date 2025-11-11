FROM python:3.11-slim

WORKDIR /app

# Install system dependencies including curl
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY flask_api/ ./flask_api/
COPY sample_data/ ./sample_data/

# Expose port
EXPOSE 5000

# Run the application
CMD ["python", "flask_api/app.py"]