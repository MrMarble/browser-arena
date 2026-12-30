FROM arena-base
COPY requirements.txt /tmp/requirements.txt
ENV FORTRESS_VERSION=153.0.8010.36
RUN pip install --no-cache-dir -r /tmp/requirements.txt \
 && playwright install-deps chromium \
 && curl -fsSL -o /tmp/fortress.tar.gz https://github.com/tiliondev/fortress/releases/download/v$FORTRESS_VERSION/fortress-v153-linux-x64.tar.gz \
 && echo "27a2661d531bbbab14875992ba44fda61622d1aaf3ee0ee5fa5d69d0d02863b6  /tmp/fortress.tar.gz" | sha256sum -c \
 && tar -xzf /tmp/fortress.tar.gz -C /opt && rm /tmp/fortress.tar.gz && chmod -R a+rX /opt/fortress-v153
COPY connector.py /opt/connector.py
RUN useradd -m arena
COPY --from=arena . /opt/arena/arena
USER arena
CMD ["xvfb-run", "-a", "python", "/opt/connector.py"]
