from dask.distributed import LocalCluster
from queue import LifoQueue

cluster_A = LocalCluster(n_workers=2, threads_per_worker=1)
cluster_B = LocalCluster(n_workers=2, threads_per_worker=1)
cluster_C = LocalCluster(n_workers=2, threads_per_worker=1)
client_A = cluster_A.get_client()
client_B = cluster_B.get_client()
client_C = cluster_C.get_client()

class DistributionService:
    def queue_tasks(self, tasks: list):
        task_queue = LifoQueue()
        for task in tasks:
            task_queue.put(task)

