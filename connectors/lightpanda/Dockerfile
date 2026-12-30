FROM arena-base
COPY requirements.txt /tmp/requirements.txt
ENV LIGHTPANDA_DISABLE_TELEMETRY=true
RUN pip install --no-cache-dir -r /tmp/requirements.txt
COPY connector.py /opt/connector.py
RUN useradd -m arena
COPY --from=arena . /opt/arena/arena
USER arena
CMD ["python", "/opt/connector.py"]
