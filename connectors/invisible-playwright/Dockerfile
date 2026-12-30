FROM arena-base
COPY requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt \
 && apt-get update && apt-get install -y --no-install-recommends libgtk-3-0 libasound2 && rm -rf /var/lib/apt/lists/*
RUN useradd -m arena
USER arena
RUN invisible-playwright fetch
COPY connector.py /opt/connector.py
COPY --from=arena . /opt/arena/arena
CMD ["xvfb-run", "-a", "python", "/opt/connector.py"]
