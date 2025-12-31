FROM python:3.11-slim

# Install ffmpeg
RUN apt-get update && \
    apt-get install -y ffmpeg && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install Python dependencies
RUN pip install --no-cache-dir \
    requests==2.31.0 \
    m3u8==3.5.0 \
    aiohttp==3.9.1 \
    aiofiles==23.2.1

# Copy application
COPY downloader.py .

# Create downloads directory
RUN mkdir -p /downloads

# Set the entrypoint
ENTRYPOINT ["python", "downloader.py"]
