from concurrent.futures import ThreadPoolExecutor
import logging
import threading

from projects.rsi_content_agent.libs.application.commands.workspace__command import now

logger = logging.getLogger(__name__)


class WorkerCommand:
    def __init__(self, workspace, lease):
        self.workspace, self.lease = workspace, lease
        self.stop = threading.Event()
        self.thread = None

    def start(self):
        self.lease.acquire()
        try:
            self.workspace.initialize()
            self.stop.clear()
            self.thread = threading.Thread(target=self._run, name='rsi-scheduler', daemon=True)
            self.thread.start()
        except BaseException:
            self.lease.release()
            raise

    def _run(self):
        with ThreadPoolExecutor(max_workers=1, thread_name_prefix='rsi-task') as executor:
            future = None
            while not self.stop.is_set():
                try:
                    self.workspace.tick()
                    if future is None or future.done():
                        if future is not None:
                            finished, future = future, None
                            finished.result()
                        future = executor.submit(self.workspace.process_next)
                except Exception as error:
                    # A locked database may block both the tick and its error receipt.
                    # Keep the next tick alive without replaying the interrupted call.
                    try:
                        with self.workspace.database.connect(True) as db:
                            self.workspace.writer.put('runtime', {
                                'id': 'worker', 'heartbeat': now(), 'state': 'error', 'error': str(error)[:500]
                            }, db)
                    except Exception as receipt_error:
                        logger.error("工作台轮询失败（%s），状态写入失败（%s），下轮继续检查队列",
                                     type(error).__name__, type(receipt_error).__name__)
                self.stop.wait(2)

    def shutdown(self):
        self.stop.set()
        if self.thread:
            self.thread.join(timeout=250)
            if self.thread.is_alive():
                raise RuntimeError('执行槽尚未退出，保留进程锁直到进程结束')
        self.lease.release()

