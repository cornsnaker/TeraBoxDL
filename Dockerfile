# Use Python 3.11 (as in the repo's setup guide)
FROM python:3.11-slim

# Install system dependencies (optional but useful for some Python wheels)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Create a non-root user
RUN groupadd -r app && useradd -r -g app app

# Set work directory
WORKDIR /app

# Copy requirements first (for better Docker layer caching)
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the project
COPY . .

# Environment variables (leave empty here; override with -e or in docker-compose)
ENV BOT_TOKEN="" \
    API_ID="" \
    API_HASH="" \
    ADMINS="" \
    LOG_CHANNEL="" \
    MONGO_URI="" \
    PYTHONUNBUFFERED=1

# Switch to non-root user
USER app

# Start the bot
CMD ["python", "terabox.py"]
