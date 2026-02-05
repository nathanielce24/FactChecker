# Use Python 3.11 slim image as base
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies required by newspaper3k and other packages
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    libxml2-dev \
    libxslt-dev \
    libjpeg-dev \
    zlib1g-dev \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements file
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy large data files early (cached unless they change)
# ckpts directory excluded - minicheck pipeline is disabled
COPY fever_embedding/ ./fever_embedding/
COPY liar_embedding/ ./liar_embedding/
COPY scifact_embedding/ ./scifact_embedding/

# Copy application code last (changes frequently)
COPY main.py .
COPY models.py .
COPY clients/ ./clients/
COPY pipeline_services/ ./pipeline_services/
COPY claim_database_search/ ./claim_database_search/
COPY ui/ ./ui/
COPY utils/ ./utils/
COPY prompts/ ./prompts/

# Expose port for NiceGUI
EXPOSE 8080

# Set environment variables
ENV PYTHONUNBUFFERED=1

# Run the application
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8080"]
