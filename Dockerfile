# Use Python 3.11 as referenced in the repository setup args
FROM python:3.11-slim-buster

# Set the working directory inside the container
WORKDIR /app

# Install system dependencies
# - git: often needed if requirements.txt contains git links
# - ffmpeg: standard requirement for Telegram media bots
# - build-essential: for compiling Python C-extensions (like tgcrypto)
RUN apt-get update && apt-get install -y \
    git \
    ffmpeg \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements.txt first to leverage Docker cache
COPY requirements.txt .

# Install Python dependencies
RUN pip3 install --no-cache-dir -r requirements.txt

# Copy the rest of the application code
COPY . .

# Command to run the bot
CMD ["python3", "terabox.py"]
