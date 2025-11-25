# ===========================
# AI Carbon Tracker – Dockerfile
# OPTION A (CPU-only base)
# ===========================

# 1. Use official lightweight Python image
FROM python:3.10-slim

# 2. Create working directory
WORKDIR /app

# 3. Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

# 4. Copy requirements
COPY requirements.txt .

# 5. Install Python packages
RUN pip install --no-cache-dir -r requirements.txt

# 6. Copy entire project into container
COPY . .

# 7. Expose Streamlit default port
EXPOSE 8501

# 8. Streamlit fix (allow external access)
ENV STREAMLIT_SERVER_HEADLESS=true
ENV STREAMLIT_SERVER_ENABLECORS=false
ENV STREAMLIT_SERVER_ENABLEXSRSFPROTECTION=false
ENV STREAMLIT_SERVER_PORT=8501

# 9. Default command — run Streamlit dashboard
CMD ["streamlit", "run", "Dashboard/dashboard.py"]
