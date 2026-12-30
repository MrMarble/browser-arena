"""Memory and CPU used by the connector's container: connector, library and browser together."""

import threading
import time
from pathlib import Path

CGROUP = Path("/sys/fs/cgroup")
INTERVAL = 0.05


def read_stats(name: str) -> dict[str, int]:
    return {key: int(value) for key, value in (line.split() for line in (CGROUP / name).read_text().splitlines())}


class Usage:
    def __init__(self):
        self.peak = 0
        if (CGROUP / "memory.stat").is_file():  # cgroup v2
            threading.Thread(target=self._sample, daemon=True).start()

    def _sample(self):
        while True:
            # Process and shared memory only: the page cache depends on what ran before on the machine.
            stats = read_stats("memory.stat")
            self.peak = max(self.peak, stats["anon"] + stats["shmem"])
            time.sleep(INTERVAL)

    def read(self) -> dict:
        if not self.peak:
            return {}
        return {
            "memory_mb": round(self.peak / 2**20, 1),
            "cpu_seconds": round(read_stats("cpu.stat")["usage_usec"] / 1e6, 2),
        }
