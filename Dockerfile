# Dockerfile for ROS applications

FROM python:3.9-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    git \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .
COPY applications/dashboard/requirements.txt ./dashboard-requirements.txt

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt
RUN pip install --no-cache-dir -r dashboard-requirements.txt

# Copy application code
COPY . .

# Install ROS package
RUN pip install -e .

# Expose dashboard port
EXPOSE 5000

# Environment variables
ENV PYTHONUNBUFFERED=1
ENV ROS_LOG_LEVEL=INFO

# Default command (can be overridden)
CMD ["python", "applications/dashboard/app.py"]
