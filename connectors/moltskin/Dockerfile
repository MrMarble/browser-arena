FROM arena-base
COPY requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt \
 && playwright install-deps chromium \
 && useradd -m arena
USER arena
# Download the patched kernel at build time; the SDK verifies its SHA-256.
RUN moltskin install
USER root
# Docker needs --no-sandbox and the SDK takes no extra flags, so it gets a wrapper around the kernel.
RUN printf '#!/bin/sh\nexec %s --no-sandbox "$@"\n' "$(find /home/arena/.local/share/Moltskin/kernels -name chrome -type f)" \
      > /opt/moltskin-chrome \
 && chmod +x /opt/moltskin-chrome
ENV MOLTSKIN_CHROMIUM_BINARY=/opt/moltskin-chrome
COPY connector.py /opt/connector.py
COPY --from=arena . /opt/arena/arena
USER arena
CMD ["xvfb-run", "-a", "python", "/opt/connector.py"]
