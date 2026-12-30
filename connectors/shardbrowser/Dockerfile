FROM arena-base
COPY requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt \
 && apt-get update && apt-get install -y --no-install-recommends unzip libnss3 libatk-bridge2.0-0 libcups2 libxkbcommon0 libxcomposite1 libxdamage1 libxfixes3 libxrandr2 libgbm1 libpango-1.0-0 libcairo2 libasound2 libxshmfence1 && rm -rf /var/lib/apt/lists/*
RUN useradd -m arena
USER arena
RUN python -c 'from shardx import ShardX; sdk = ShardX(); sdk.runtime.install(); sdk.list_profiles()'
COPY connector.py /opt/connector.py
COPY --from=arena . /opt/arena/arena
CMD ["xvfb-run", "-a", "python", "/opt/connector.py"]
