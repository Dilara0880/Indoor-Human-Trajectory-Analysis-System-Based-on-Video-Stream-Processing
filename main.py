import cv2
import argparse
import os
import time

from custom_io.video_reader import VideoReader
from detection.detector import DetectorTracker
from trajectories.trajectory_builder import TrajectoryBuilder
from tracking.stable_tracker import StableTracker
from tracking.reid_tracker import ReIDTracker
from tracking.id_mapper import IDMapper

from analytics.heatmap import Heatmap
from analytics.loitering import LoiteringDetector
from analytics.clustering import TrajectoryClustering

from data.exporter import DataExporter

def get_color(track_id):
    return (
        int(track_id * 37) % 255,
        int(track_id * 17) % 255,
        int(track_id * 29) % 255
    )


def draw(frame, tracks):
    for track in tracks:
        x, y, w, h = track["bbox"]
        track_id = track["id"]

        color = get_color(track_id)

        cv2.rectangle(frame, (x, y), (x + w, y + h), color, 2)

        cv2.putText(frame,
                    f"ID: {track_id}",
                    (x, y - 10),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    color,
                    2)


def draw_trajectories(frame, trajectories):
    for track_id, points in trajectories.items():

        color = get_color(track_id)

        for i in range(1, len(points)):
            x1, y1, _ = points[i - 1]
            x2, y2, _ = points[i]

            cv2.line(frame, (x1, y1), (x2, y2), color, 2)


def main(save_video=False):

    video_path = "test_input/1_cut.mp4"

    reader = VideoReader(video_path)
    detector_tracker = DetectorTracker()

    trajectory_builder = TrajectoryBuilder()
    stable_tracker = StableTracker(max_distance=100)
    reid_tracker = ReIDTracker(max_distance=120, max_time_gap=1.5)
    id_mapper = IDMapper()

    heatmap = None
    loitering = LoiteringDetector(time_threshold=3, distance_threshold=120)
    clustering = TrajectoryClustering(eps=150, min_samples=1)

    writer = None

    filename = os.path.splitext(os.path.basename(video_path))[0]

    # --- save video ---
    if save_video:
        os.makedirs("test_output", exist_ok=True)

        output_path = f"test_output/{filename}_result.mp4"

        fps = reader.cap.get(cv2.CAP_PROP_FPS)
        width = int(reader.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(reader.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

        fourcc = cv2.VideoWriter_fourcc(*"mp4v")
        writer = cv2.VideoWriter(output_path, fourcc, fps, (width, height))

    frame_count = 0
    all_events = []
    
    for frame in reader.read():

        timestamp = time.time()
        frame_count += 1

        # --- 1. detection + tracking ---
        raw_tracks = detector_tracker.detect_and_track(frame)

        # --- 2. stabilization ---
        tracks = stable_tracker.update(raw_tracks)

        # --- 3. re-id ---
        tracks = reid_tracker.update(tracks, timestamp)
        # tracks = id_mapper.map(tracks)

        # --- 4. trajectories ---
        trajectory_builder.update(tracks, timestamp)
        trajectories = trajectory_builder.get_trajectories()

        # --- 5. heatmap ---
        if heatmap is None:
            h, w = frame.shape[:2]
            heatmap = Heatmap(w, h)

        heatmap.update(tracks)

        # --- 6. events ---
        events = loitering.update(trajectories)
        all_events.extend(events)

        # --- 7. visualization ---
        frame_vis = heatmap.draw(frame.copy())

        draw(frame_vis, tracks)
        draw_trajectories(frame_vis, trajectories)

        # --- FPS ---
        cv2.putText(frame_vis,
                    f"Frame: {frame_count}",
                    (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (255, 255, 255),
                    2)

        # --- saving ---
        if writer is not None:
            writer.write(frame_vis)

        cv2.imshow("Tracking System", frame_vis)

        if cv2.waitKey(1) & 0xFF == 27:
            break

    # --- final analytics ---
    trajectories = trajectory_builder.get_trajectories()
    clusters = clustering.cluster(trajectories)

    print("\n=== FINAL RESULTS ===")
    print(f"Total trajectories: {len(trajectories)}")
    print(f"Clusters: {clusters}")
    print(f"Loitering events: {all_events[:10]}")

    os.makedirs("output_json", exist_ok=True)
    if heatmap is not None:
        DataExporter.export(
            trajectories=trajectories,
            events=all_events,
            heatmap=heatmap,
            output_path=f"output_json/{filename}.json"
        )

    if writer is not None:
        writer.release()

    cv2.destroyAllWindows()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--save-video", action="store_true")

    args = parser.parse_args()

    main(save_video=args.save_video)