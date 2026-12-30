FROM arena-base
COPY requirements.txt /tmp/requirements.txt
ENV PLAYWRIGHT_BROWSERS_PATH=/opt/browsers
RUN pip install --no-cache-dir -r /tmp/requirements.txt \
 && playwright install --with-deps chromium firefox
RUN useradd -m arena
USER arena
COPY connector.py /opt/connector.py
COPY --from=arena . /opt/arena/arena
CMD ["xvfb-run", "-a", "python", "/opt/connector.py"]
