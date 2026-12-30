FROM arena-base
COPY requirements.txt /tmp/requirements.txt
ENV OBSCURA_VERSION=0.3.0
RUN pip install --no-cache-dir -r /tmp/requirements.txt \
 && for build in default: stealth:-stealth; do \
      name=${build%%:*}; suffix=${build#*:}; mkdir -p /opt/obscura/$name \
   && curl -fsSL -o /tmp/$name.tar.gz https://github.com/h4ckf0r0day/obscura/releases/download/v$OBSCURA_VERSION/obscura-x86_64-linux$suffix.tar.gz \
   && tar -xzf /tmp/$name.tar.gz -C /opt/obscura/$name || exit 1; \
    done \
 && echo "ec768f4ebe0148c32985e62114397a86974691e9f0364d14b24057aab4df1bdd  /tmp/default.tar.gz" | sha256sum -c \
 && echo "193a552e1a50cdc440bd126d6c1aaa71126b11cb4395bd3b579daa81b320f2a0  /tmp/stealth.tar.gz" | sha256sum -c \
 && rm /tmp/*.tar.gz
COPY connector.py /opt/connector.py
RUN useradd -m arena
COPY --from=arena . /opt/arena/arena
USER arena
CMD ["python", "/opt/connector.py"]
