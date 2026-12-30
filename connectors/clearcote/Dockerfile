FROM arena-base
COPY requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt \
 && playwright install-deps chromium
RUN useradd -m arena
USER arena
RUN clearcote install
COPY connector.py /opt/connector.py
COPY --from=arena . /opt/arena/arena
CMD ["xvfb-run", "-a", "python", "/opt/connector.py"]
