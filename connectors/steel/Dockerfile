# Steel's official image, which already has Chromium, Node and Xvfb.
FROM ghcr.io/steel-dev/steel-browser-api@sha256:e3a8abb3d073fc7e23111bcbff20cf57c8d2465e8bb69eb768ccae4be4bf98e8
ENV PYTHONUNBUFFERED=1 PYTHONPATH=/opt/arena STEEL_VERSION=e3a8abb3d073
RUN apt-get update && apt-get install -y --no-install-recommends python3-venv xauth libatomic1 && rm -rf /var/lib/apt/lists/* \
 && python3 -m venv /opt/venv
COPY requirements.txt /tmp/requirements.txt
RUN /opt/venv/bin/pip install --no-cache-dir -r /tmp/requirements.txt
RUN useradd -m arena && mkdir -p /files && chown -R arena /files /app
COPY connector.py /opt/connector.py
COPY --from=arena . /opt/arena/arena
USER arena
WORKDIR /app
ENTRYPOINT []
# Steel starts Chromium without XAUTHORITY, so the display has access control off (-ac), with the default screen.
CMD ["xvfb-run", "-a", "-s", "-screen 0 1280x1024x24 -ac", "/opt/venv/bin/python", "/opt/connector.py"]
