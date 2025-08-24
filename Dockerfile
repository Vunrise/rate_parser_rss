FROM python:3.11-slim

RUN apt-get update && apt-get install -y \
    wget unzip gnupg xvfb curl \
    fonts-liberation libnss3 libatk-bridge2.0-0 libxss1 libasound2 libgbm-dev libgtk-3-0 xdg-utils cron \
 && curl -sSL https://dl.google.com/linux/direct/google-chrome-stable_current_amd64.deb -o chrome.deb \
 && apt install -y ./chrome.deb \
 && rm chrome.deb \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN chmod +x /app/entrypoint.sh

CMD ["/app/entrypoint.sh"]
