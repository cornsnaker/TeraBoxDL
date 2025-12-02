FROM python:3.10-slim

# Install system dependencies
# aria2: for downloading files
# ffmpeg: for video processing
RUN apt-get update && apt-get install -y \
    aria2 \
    ffmpeg \
    git \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy requirements file
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Set the entrypoint
CMD ["python", "-m", "TeraBoxDownloader"]
