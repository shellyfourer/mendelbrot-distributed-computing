"""
Run with:  pip install pytest "dask[distributed]"
           pytest -v test_distribution_service.py

Most tests use a fake client, so we decide exactly when something fails.
The last test uses real Dask clusters and actually shuts one down.
"""

import threading
import time

import pytest
from dask.distributed import LocalCluster

import src.coordinator.services.distribution_service as ds
from src.coordinator.services.distribution_service import DistributionService, Task


class FakeFuture:
    def __init__(self, func=None, args=(), done=True):
        self.value, self.error = None, None
        self.status = "pending"
        if done:
            try:
                self.value = func(*args)
                self.status = "finished"
            except Exception as e:  # noqa: BLE001 - mimics a future, must capture any error
                self.error, self.status = e, "error"

    def done(self):
        return self.status != "pending"

    def result(self, timeout=None):
        if self.error:
            raise self.error
        return self.value


class FakeClient:
    def __init__(self, threads=2, fails=False, hangs=False):
        self.status = "running"
        self.threads, self.fails, self.hangs = threads, fails, hangs
        self.received = []

    def nthreads(self):
        return {"worker": self.threads}

    def submit(self, func, *args, pure=False):
        self.received.append(args)
        if self.hangs:
            return FakeFuture(done=False)
        if self.fails:

            def func(*_):
                raise ValueError("cluster couldn't do it")

        return FakeFuture(func, args)


def square(n):
    return n * n


@pytest.fixture(autouse=True)
def no_waiting(monkeypatch, request):
    if "real" not in request.node.name:
        monkeypatch.setattr(ds.time, "sleep", lambda _: None)


def make(clients, n):
    service = DistributionService(clients)
    service.queue_tasks([Task(square, (i,)) for i in range(n)])
    return service


# --- LIFO ---


def test_newest_task_goes_first():
    client = FakeClient(threads=1)
    make({"A": client}, 5).distribute()
    assert client.received == [(4,), (3,), (2,), (1,), (0,)]


def test_skipped_tasks_keep_their_order():
    service = make({}, 4)
    queued = list(service.task_queue.queue)
    queued[3].tried.add("A")
    queued[2].tried.add("A")
    assert service._next_task("A") is queued[1]
    assert service.task_queue.queue == [queued[0], queued[2], queued[3]]


# --- distributing ---


def test_all_tasks_complete():
    clients = {name: FakeClient() for name in "ABC"}
    results, failed = make(clients, 30).distribute()
    assert sorted(results) == [i * i for i in range(30)]
    assert failed == []


def test_cluster_never_gets_more_than_its_threads():
    client = FakeClient(threads=2)
    service = make({"A": client}, 10)
    service._assign_tasks()
    assert len(client.received) == 2


def test_empty_queue():
    assert make({"A": FakeClient()}, 0).distribute() == ([], [])


# --- cluster failures ---


def test_dead_cluster_is_removed():
    client = FakeClient()
    service = make({"A": client, "B": FakeClient()}, 0)
    client.status = "closed"
    service._check_clusters()
    assert list(service.clients) == ["B"]


def test_cluster_without_workers_is_removed():
    service = make({"A": FakeClient(threads=0), "B": FakeClient()}, 0)
    service._check_clusters()
    assert list(service.clients) == ["B"]


def test_running_tasks_return_to_queue_when_cluster_dies():
    b = FakeClient(hangs=True)
    service = make({"B": b}, 2)
    service._assign_tasks()
    assert service.task_queue.empty()
    b.status = "closed"
    service._check_clusters()
    assert service.task_queue.qsize() == 2
    assert service.running == {}


def test_returned_task_is_finished_by_another_cluster():
    b = FakeClient(threads=1, hangs=True)
    service = make({"B": b}, 1)
    service._assign_tasks()
    b.status = "closed"
    service.clients["A"] = a = FakeClient()
    results, failed = service.distribute()
    assert a.received == [(0,)]
    assert results == [0] and failed == []


def test_all_clusters_down_raises():
    client = FakeClient()
    client.status = "closed"
    service = make({"A": client}, 3)
    with pytest.raises(RuntimeError, match="All clusters are down"):
        service.distribute()
    assert service.task_queue.qsize() == 3


# --- never the same cluster twice ---


def test_task_that_fails_on_b_is_done_by_another_cluster():
    clients = {"B": FakeClient(threads=1, fails=True), "A": FakeClient(threads=1)}
    results, failed = make(clients, 1).distribute()
    assert clients["B"].received == [(0,)]
    assert clients["A"].received == [(0,)]
    assert results == [0] and failed == []


def test_no_cluster_gets_the_same_task_twice():
    clients = {name: FakeClient(fails=True) for name in "ABC"}
    make(clients, 20).distribute()
    for client in clients.values():
        assert len(client.received) == len(set(client.received))


def test_task_that_fails_everywhere_ends_up_in_failed():
    clients = {name: FakeClient(fails=True) for name in "ABC"}
    results, failed = make(clients, 1).distribute()
    assert results == []
    assert len(failed) == 1
    assert failed[0][0].tried == {"A", "B", "C"}


# --- the real thing ---


def slow_square(n):
    time.sleep(1)
    return n * n


def test_real_dask_cluster_dies_midway():
    clusters = {
        n: LocalCluster(n_workers=2, threads_per_worker=1, dashboard_address=None)
        for n in "ABC"
    }
    clients = {n: c.get_client() for n, c in clusters.items()}
    timer = threading.Timer(2.5, clusters["B"].close)
    try:
        service = DistributionService(clients)
        service.queue_tasks([Task(slow_square, (i,)) for i in range(40)])
        timer.start()
        results, failed = service.distribute()
        assert "B" not in service.clients
        assert sorted(results) == [i * i for i in range(40)]
        assert failed == []
    finally:
        timer.cancel()
        for n, cluster in clusters.items():
            clients[n].close()
            cluster.close()
