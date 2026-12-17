import logging
import time
from dataclasses import dataclass, field
from queue import LifoQueue

from dask.distributed import LocalCluster

logger = logging.getLogger(__name__)


@dataclass
class Task:
    func: callable
    args: tuple = ()
    tried: set = field(default_factory=set)  # clusters that already got this task


class DistributionService:
    def __init__(self, clients: dict):
        self.clients = dict(clients)  # only the clusters we believe are healthy
        self.task_queue = LifoQueue()
        self.running = {}  # future -> (task, cluster name)
        self.results = []
        self.failed = []

    def queue_tasks(self, tasks: list):
        for task in tasks:
            self.task_queue.put(task)

    def distribute(self):
        while not self.task_queue.empty() or self.running:
            self._check_clusters()
            if not self.clients:
                raise RuntimeError(
                    "All clusters are down, tasks are still in the queue"
                )
            self._drop_impossible_tasks()
            self._assign_tasks()
            self._collect_finished()
            time.sleep(0.1)
        return self.results, self.failed

    def _capacity(self, client):
        try:
            if client.status != "running":
                return 0
            return sum(client.nthreads().values())
        except Exception:
            logger.warning(
                "Could not reach cluster, treating it as down", exc_info=True
            )
            return 0

    def _check_clusters(self):
        for name, client in list(self.clients.items()):
            if self._capacity(client) == 0:
                self._cluster_failed(name)

    def _cluster_failed(self, name):
        if self.clients.pop(name, None) is None:
            return
        print(f"{name} failed, returning its tasks to the queue")
        for future, (task, owner) in list(self.running.items()):
            if owner != name:
                continue
            del self.running[future]
            if future.status == "finished":
                try:
                    self.results.append(future.result(timeout=2))
                    continue
                except Exception:
                    logger.warning(
                        "Could not fetch result from %s, requeueing",
                        name,
                        exc_info=True,
                    )
            self.task_queue.put(task)

    def _next_task(self, name):
        """Newest task in the queue that this cluster hasn't had yet."""
        skipped, found = [], None
        while not self.task_queue.empty():
            task = self.task_queue.get()
            if name not in task.tried:
                found = task
                break
            skipped.append(task)
        for task in reversed(skipped):  # put them back in the original order
            self.task_queue.put(task)
        return found

    def _drop_impossible_tasks(self):
        waiting = []
        while not self.task_queue.empty():
            waiting.append(self.task_queue.get())
        for task in reversed(waiting):
            if set(self.clients) <= task.tried:
                self.failed.append(
                    (
                        task,
                        f"failed on every available cluster, tried {sorted(task.tried)}",
                    )
                )
            else:
                self.task_queue.put(task)

    def _assign_tasks(self):
        for name, client in list(self.clients.items()):
            busy = sum(owner == name for _, owner in self.running.values())
            for _ in range(self._capacity(client) - busy):
                task = self._next_task(name)
                if task is None:
                    break
                try:
                    future = client.submit(task.func, *task.args, pure=False)
                except Exception:
                    logger.warning("Could not submit task to %s", name, exc_info=True)
                    self.task_queue.put(task)
                    self._cluster_failed(name)
                    break
                task.tried.add(name)
                self.running[future] = (task, name)

    def _collect_finished(self):
        for future, (task, name) in list(self.running.items()):
            if future not in self.running or not future.done():
                continue
            try:
                result = future.result(timeout=5)
            except Exception as e:  # noqa: BLE001 - a task can raise anything
                del self.running[future]
                print(
                    f"task {task.args} failed on {name} ({type(e).__name__}), requeueing"
                )
                self.task_queue.put(task)
            else:
                del self.running[future]
                self.results.append(result)


def work(n):
    time.sleep(2)
    return n * n


if __name__ == "__main__":
    clusters = {
        name: LocalCluster(n_workers=2, threads_per_worker=1, dashboard_address=None)
        for name in ("A", "B", "C")
    }
    clients = {name: c.get_client() for name, c in clusters.items()}

    service = DistributionService(clients)
    service.queue_tasks([Task(work, (i,)) for i in range(30)])
    results, failed = service.distribute()
    print(sorted(results))
    print("failed:", failed)

    for name, client in clients.items():
        client.close()
        clusters[name].close()
