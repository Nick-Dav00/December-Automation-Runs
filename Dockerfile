# Dockerfile for December Automation Run Tracker
FROM python:3.11-slim

WORKDIR /app

# Copy application files
COPY server.py index.html README.md ./

# Create data directory for SQLite database persistence
RUN mkdir -p /app/data

# Expose HTTP port
EXPOSE 8080

# Environment defaults
ENV PORT=8080
ENV HOST=0.0.0.0

# Start server
CMD ["python3", "server.py", "--host", "0.0.0.0", "--port", "8080"]
