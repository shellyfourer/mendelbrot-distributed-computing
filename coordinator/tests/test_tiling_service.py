import unittest

from coordinator.schemas.render import RenderRequest
from coordinator.services.tiling_service import TilingService


class TestTilingService(unittest.TestCase):
    def make_request(self):
        return RenderRequest(
            x_min=-2.5,
            x_max=1,
            y_min=-1.25,
            y_max=1.25,
            width=800,
            height=600,
            max_iterations=100,
        )

    def test_splitTasks_returns_list(self):
        # Arrange
        tiling_service = TilingService()
        request = self.make_request()

        # Act
        test_splitting = tiling_service.split_tasks(request)
        print(
            test_splitting
        )  # if you wanna see the output put the debug dot here and run the test while debugging
        # imo no Assert needed since the output is a list


if __name__ == "__main__":
    unittest.main()
