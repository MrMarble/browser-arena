FROM python:3.12-slim-bookworm
ENV PYTHONUNBUFFERED=1 PYTHONPATH=/opt/arena
COPY --from=arena . /opt/arena/arena
CMD ["python", "-m", "arena.server"]
