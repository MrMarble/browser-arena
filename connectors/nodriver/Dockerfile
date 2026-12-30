FROM arena-base
COPY requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt
COPY connector.py /opt/connector.py
RUN useradd -m arena
USER arena
CMD ["xvfb-run", "-a", "python", "/opt/connector.py"]
