FROM arena-base
COPY requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt
# Headed mode imports pyautogui, which needs Tk.
RUN apt-get update && apt-get install -y --no-install-recommends tk && rm -rf /var/lib/apt/lists/*
RUN useradd -m arena
USER arena
# SeleniumBase writes `downloaded_files` in the working directory.
WORKDIR /home/arena
COPY connector.py /opt/connector.py
COPY --from=arena . /opt/arena/arena
CMD ["xvfb-run", "-a", "python", "/opt/connector.py"]
