# Use official Python slim image
FROM python:3.11-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    nginx \
    certbot \
    geoipupdate \
    libnginx-mod-http-geoip2 \
    iproute2 \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Set working directory inside the container
WORKDIR /app

# Copy Python script and config files into the container
COPY redirector_automation.py .
COPY malleable.profile .
COPY blocked_ips.txt .
COPY banned_words.txt .
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Expose ports for HTTP and HTTPS
EXPOSE 80 443

# Start your Python redirector automation script when the container runs
CMD ["python", "redirector_automation.py"]
