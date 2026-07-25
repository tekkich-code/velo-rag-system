# Base image for production
FROM python:3.12-slim

# Set working directory
WORKDIR /app

# Install dependencies first (for better caching)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy project files
COPY . .

# Run the application with unbuffered output
CMD ["python", "-u", "bot.py"]