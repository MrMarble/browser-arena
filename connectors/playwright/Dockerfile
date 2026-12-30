FROM arena-base
COPY requirements.txt /tmp/requirements.txt
ENV PLAYWRIGHT_BROWSERS_PATH=/opt/browsers
RUN pip install --no-cache-dir -r /tmp/requirements.txt \
 && playwright install --with-deps chromium firefox
COPY connector.py /opt/connector.py
RUN useradd -m arena
COPY --from=arena . /opt/arena/arena
USER arena
CMD ["xvfb-run", "-a", "python", "/opt/connector.py"]
