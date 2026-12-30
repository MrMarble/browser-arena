FROM python:3.12-slim-bookworm
RUN apt-get update \
 && apt-get install -y --no-install-recommends xvfb xauth libatomic1 fonts-liberation fonts-dejavu-core fonts-noto-color-emoji \
 && apt-get install -y --no-install-recommends chromium curl \
 && curl -fsSL -o /tmp/chrome.deb https://dl.google.com/linux/direct/google-chrome-stable_current_amd64.deb \
 && apt-get install -y --no-install-recommends /tmp/chrome.deb \
 && rm -rf /tmp/chrome.deb /var/lib/apt/lists/*
ENV LANG=C.UTF-8 TZ=UTC PYTHONUNBUFFERED=1 PYTHONPATH=/opt/arena
COPY arena /opt/arena/arena
COPY suite /opt/arena/suite
