from cv.trajectories.postprocessing.stabilizer import (
    TrajectoryStabilizer
)

from trajectories.postprocessing.identity_recovery import (
    TrajectoryIdentityRecovery
)


class TrajectoryPostprocessor:

    def __init__(self):

        self.stabilizer = (
            TrajectoryStabilizer(
                alpha=0.6
            )
        )

        self.identity_recovery = (
            TrajectoryIdentityRecovery(
                max_distance=120,
                max_time_gap=1.5
            )
        )

    def process(self, trajectories):

        trajectories = (
            self.stabilizer.process(
                trajectories
            )
        )

        trajectories = (
            self.identity_recovery.process(
                trajectories
            )
        )

        return trajectories