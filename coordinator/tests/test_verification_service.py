from unittest.mock import Mock

import pytest

from coordinator.services.verification_service import VerificationService


def make_client(status="running", workers=None):
    client = Mock()
    client.status = status
    client.nthreads.return_value = workers or {}
    return client


def test_capacity_is_sum_of_all_worker_threads():
    # Arrange
    client = make_client(workers={"worker-1": 2, "worker-2": 3})
    verifier = VerificationService()

    # Act
    capacity = verifier.capacity(client)

    # Assert
    assert capacity == 5


@pytest.mark.parametrize("status", ["closed", "closing", "connecting"])
def test_capacity_is_zero_when_client_is_not_running(status):
    # Arrange
    client = make_client(status=status, workers={"worker-1": 2})
    verifier = VerificationService()

    # Act
    capacity = verifier.capacity(client)

    # Assert
    assert capacity == 0


@pytest.mark.parametrize("error", [OSError, TimeoutError, RuntimeError])
def test_capacity_is_zero_when_cluster_cannot_be_reached(error):
    # Arrange
    client = make_client()
    client.nthreads.side_effect = error
    verifier = VerificationService()

    # Act
    capacity = verifier.capacity(client)

    # Assert
    assert capacity == 0


@pytest.mark.parametrize(
    ("workers", "expected"),
    [({"worker-1": 2}, True), ({}, False)],
    ids=["has workers", "no workers"],
)
def test_is_healthy(workers, expected):
    # Arrange
    client = make_client(workers=workers)
    verifier = VerificationService()

    # Act
    healthy = verifier.is_healthy(client)

    # Assert
    assert healthy is expected
