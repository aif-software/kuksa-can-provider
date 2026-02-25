from typing import Any, Dict
from dbcfeederlib.canclient import CANClient

import threading
import time


class CANRecorder:

    # Constructor assigns kwargs to client and creates attribute for it.
    def __init__(self, can_fd, can_port, dumpfile) -> None:
        can_kwargs: Dict[str, Any] = {
                    "interface": "socketcan",
                    "channel": can_port,
                    "fd": can_fd
                }

        if dumpfile is not None:
            can_kwargs["interface"] = "virtual"
            can_kwargs["bitrate"] = 500000

        self._can_client = CANClient(**can_kwargs)
        self._running = True

    def start(self):
        self._worker = threading.Thread(target=self._file_worker)
        self._worker.start()

    def stop(self):
        self._can_client.stop()
        self._running = False

    def _file_worker(self):
        with open(f"candump-{time.time()}.log", "w") as f:
            while self._running:
                msg = self._can_client.recv()
                if msg is not None:
                    f.write(f"{msg.get_candump()}\n")
