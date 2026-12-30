FROM arena-base
COPY requirements.txt /tmp/requirements.txt
ENV MOLI_VERSION=1.1.38
RUN pip install --no-cache-dir -r /tmp/requirements.txt \
 && curl -fsSL -o /tmp/moli.tar.gz https://github.com/lexmount/moli/releases/download/v$MOLI_VERSION/moli-x86_64-unknown-linux-gnu.tar.gz \
 && echo "07c42bbd7c505fdd044de979e8911d341c1732ecd32468a849d671b205780f02  /tmp/moli.tar.gz" | sha256sum -c \
 && mkdir /opt/moli && tar -xzf /tmp/moli.tar.gz -C /opt/moli && rm /tmp/moli.tar.gz \
 && ln -s "$(find /opt/moli -type f -name moli)" /usr/local/bin/moli
COPY connector.py /opt/connector.py
RUN useradd -m arena
COPY --from=arena . /opt/arena/arena
USER arena
CMD ["python", "/opt/connector.py"]
