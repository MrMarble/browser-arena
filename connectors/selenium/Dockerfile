FROM arena-base
COPY requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt \
 && apt-get update && apt-get install -y --no-install-recommends chromium-driver firefox-esr && rm -rf /var/lib/apt/lists/*
COPY connector.py /opt/connector.py
COPY --from=arena . /opt/arena/arena
RUN useradd -m arena
ENV SE_SKIP_DRIVER_IN_PATH=true
USER arena
# Let Selenium Manager download the drivers now, not on every run.
RUN cd /opt && python -c 'import connector; [connector.start(True, b).quit() for b in ("chrome", "firefox")]'
COPY connector.py /opt/connector.py
COPY --from=arena . /opt/arena/arena
CMD ["xvfb-run", "-a", "python", "/opt/connector.py"]
