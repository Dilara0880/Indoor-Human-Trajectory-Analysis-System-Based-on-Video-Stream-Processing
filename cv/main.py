import cv2
import argparse
import os

from cv.custom_io.video_reader import VideoReader
from cv.utils.preprocessing import Preprocessor
from cv.detection.detector import DetectorTracker
from cv.trajectories.trajectory_builder import TrajectoryBuilder
from cv.trajectories.postprocessor import TrajectoryPostprocessor
from cv.analytics.heatmap import Heatmap
from cv.analytics.loitering import LoiteringDetector
from cv.analytics.clustering import TrajectoryClustering
from cv.data.exporter import DataExporter
from cv.utils.drawing import draw_bbox, draw_trajectories


def main(save_video=False):
    video_source = "test_input/Sens IP Camera retail store.mp4"

    reader = VideoReader(video_source)
    preprocessor = Preprocessor(target_size=(640, 480))
    detector_tracker = DetectorTracker()
    trajectory_builder = TrajectoryBuilder()
    trajectory_postprocessor = TrajectoryPostprocessor()

    heatmap = None

    loitering = LoiteringDetector(
        time_threshold=20,
        area_threshold=12000,
        window_size=10
    )

    clustering = TrajectoryClustering(
        eps=1.2,
        min_samples=2
    )

    writer = None
    real_time = video_source.startswith("http")

    if not real_time:
        filename = os.path.splitext(
            os.path.basename(video_source)
        )[0]
    else:
        filename = video_source.replace("/", "_")

    if save_video and not real_time:
        os.makedirs("test_output", exist_ok=True)

        output_path = f"test_output/{filename}_result.mp4"

        fps = reader.cap.get(cv2.CAP_PROP_FPS)

        width = int(
            reader.cap.get(cv2.CAP_PROP_FRAME_WIDTH)
        )

        height = int(
            reader.cap.get(cv2.CAP_PROP_FRAME_HEIGHT)
        )

        fourcc = cv2.VideoWriter_fourcc(*"mp4v")

        writer = cv2.VideoWriter(
            output_path,
            fourcc,
            fps,
            (width, height)
        )

    all_events = {}

    for data in reader.read():
        frame = data["frame"]
        timestamp = data["timestamp"]
        frame_id = data["frame_id"]

        frame_processed = preprocessor.process(frame)

        raw_tracks = detector_tracker.detect_and_track(frame_processed)

        trajectory_builder.update(
            raw_tracks,
            timestamp
        )

        trajectories = trajectory_builder.get_trajectories()

        trajectories = trajectory_postprocessor.process(
            trajectories
        )

        if heatmap is None:
            h, w = frame.shape[:2]
            heatmap = Heatmap(w, h)

        heatmap.update(raw_tracks)

        current_events = loitering.update(
            trajectories
        )

        for event in current_events:
            track_id = event["track_id"]
            all_events[track_id] = event

        frame_vis = heatmap.draw(frame.copy())

        draw_bbox(frame_vis, raw_tracks)

        draw_trajectories(
            frame_vis,
            trajectories
        )

        cv2.putText(
            frame_vis,
            f"Frame: {frame_id}",
            (10, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 255, 255),
            2
        )

        cv2.putText(
            frame_vis,
            f"Tracks: {len(raw_tracks)}",
            (10, 60),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 255, 255),
            2
        )

        cv2.putText(
            frame_vis,
            f"Trajectories: {len(trajectories)}",
            (10, 90),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 255, 255),
            2
        )

        if writer is not None:
            writer.write(frame_vis)

        cv2.imshow(
            "Trajectory Analysis System",
            frame_vis
        )

        key = cv2.waitKey(1)

        if key == 27:
            break

    trajectories = trajectory_builder.get_trajectories()

    trajectories = trajectory_postprocessor.process(
        trajectories
    )

    final_events = loitering.update(
        trajectories
    )

    clusters = clustering.cluster(trajectories)

    clustering_results = clustering.cluster_statistics(
        clusters,
        trajectories
    )

    final_loitering_frame = frame.copy()

    loitering.draw_final_loitering(
        final_loitering_frame,
        trajectories,
        final_events
    )

    frame_clustering_vis = clustering.draw_clusters(
        frame.copy(),
        trajectories,
        clusters
    )

    cv2.imshow(
        "Final Loitering Analysis",
        final_loitering_frame
    )

    cv2.imshow(
        "Trajectory Clustering",
        frame_clustering_vis
    )

    print("\n========== FINAL RESULTS ==========")

    print(
        f"Total trajectories: "
        f"{len(trajectories)}"
    )

    print(
        f"Detected loitering events: "
        f"{len(final_events)}"
    )

    print(
        f"Trajectory clusters: "
        f"{clustering_results}"
    )

    os.makedirs(
        "output_json",
        exist_ok=True
    )

    if heatmap is not None:
        DataExporter.export(
            trajectories=trajectories,
            events=list(all_events.values()),
            heatmap=heatmap,
            clusters=clustering_results,
            output_path=f"output_json/{filename}.json"
        )

    if writer is not None:
        writer.release()

    cv2.waitKey(0)
    cv2.destroyAllWindows()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--save-video",
        action="store_true"
    )

    args = parser.parse_args()

    main(save_video=args.save_video)