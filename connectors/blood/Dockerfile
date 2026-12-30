FROM arena-base
COPY requirements.txt /tmp/requirements.txt
ENV BLOOD_VERSION=0.1.13
RUN pip install --no-cache-dir -r /tmp/requirements.txt \
 && curl -fsSL -o /tmp/blood.gz https://github.com/context-dot-dev/blood-browser/releases/download/v$BLOOD_VERSION/blood-browser-linux-x64.gz \
 && echo "9ea35971e51934b295c6e6e6606f6ca60de7f0338057a55712b70b9045dd4727  /tmp/blood.gz" | sha256sum -c \
 && gunzip -c /tmp/blood.gz > /usr/local/bin/blood-browser && chmod 755 /usr/local/bin/blood-browser && rm /tmp/blood.gz
COPY connector.py /opt/connector.py
RUN useradd -m arena
COPY --from=arena . /opt/arena/arena
USER arena
CMD ["python", "/opt/connector.py"]
