import logging

logger = logging.getLogger(__name__)


class VerificationService:
    """Decides whether a cluster is able to take work."""

    def capacity(self, client) -> int:
        """Number of tasks the cluster can run at once, 0 if it's down."""
        try:
            if client.status != "running":
                return 0
            return sum(client.nthreads().values())
        except Exception:
            logger.warning(
                "Could not reach cluster, treating it as down", exc_info=True
            )
            return 0

    def is_healthy(self, client) -> bool:
        return self.capacity(client) > 0
