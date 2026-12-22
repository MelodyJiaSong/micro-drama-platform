import os
from pathlib import Path

class LeaseClient:
    """OS lock survives no crashed process; rejects a second scheduler on the same DB."""
    def __init__(self, directory: Path):
        self.path = directory / 'worker.lock'
        self.handle = None

    def acquire(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.handle = self.path.open('a+b')
        try:
            self.handle.seek(0)
            if self.path.stat().st_size == 0:
                self.handle.write(b'0')
                self.handle.flush()
            self.handle.seek(0)
            if os.name == 'nt':
                import msvcrt
                msvcrt.locking(self.handle.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(self.handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            self.handle.close()
            self.handle = None
            raise RuntimeError('已有实例使用这份数据；不能启动第二个调度器')

    def release(self):
        if self.handle:
            self.handle.close()
            self.handle = None

