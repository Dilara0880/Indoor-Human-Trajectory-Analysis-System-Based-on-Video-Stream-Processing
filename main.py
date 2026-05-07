import cv2
import argparse
import os
import time

from custom_io.video_reader import VideoReader
from utils.preprocessing import Preprocessor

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
        int(track_id * 13) % 255,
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

def draw_final_loitering(frame, trajectories, events):

    for event in events:

        track_id = event["track_id"]

        if track_id not in trajectories:
            continue

        points = trajectories[track_id]

        if len(points) < 2:
            continue

        # trajectory
        for i in range(1, len(points)):

            x1, y1, _ = points[i - 1]
            x2, y2, _ = points[i]

            cv2.line(
                frame,
                (x1, y1),
                (x2, y2),
                (0, 0, 255),
                3
            )

        # center zone
        center_x, center_y = event["center"]

        radius = int(max(event["width"], event["height"]) / 2)

        cv2.circle(
            frame,
            (center_x, center_y),
            max(radius, 40),
            (0, 0, 255),
            3
        )

        # label
        cv2.putText(
            frame,
            f"LOITERING {event['duration']:.1f}s",
            (center_x - 60, center_y - 50),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 0, 255),
            2
        )

def main(save_video=False):
    video_path= 'test_input/Sens IP Camera retail store.mp4'
    # video_path = "test_input/cropped_test_video.mp4"
    # video_path = "/Users/dilaraorazmetova/HSE/diplom/data/test_video.mp4"
    reader = VideoReader(video_path)
    preprocessor = Preprocessor(target_size=(640, 480))
    detector_tracker = DetectorTracker()

    trajectory_builder = TrajectoryBuilder()
    stable_tracker = StableTracker(max_distance=100)
    reid_tracker = ReIDTracker(max_distance=120, max_time_gap=1.5)
    id_mapper = IDMapper()

    heatmap = None
    loitering = LoiteringDetector(time_threshold=3, area_threshold=12000, window_size=10)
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
    all_events = {}
    
    for frame in reader.read():
        current_events = []

        timestamp = time.time()
        frame_count += 1

        # --- preprocessing ---
        frame_processed = preprocessor.process(frame)
        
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
        current_events.extend(events)
        for event in current_events:

            track_id = event["track_id"]

            all_events[track_id] = event

        # --- 6. heatmap visualization ---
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
    final_events = loitering.update(trajectories)
    clusters = clustering.cluster(trajectories)
    
    # --- final loitering visualization ---
    final_loitering_frame = frame.copy()

    draw_final_loitering(
        final_loitering_frame,
        trajectories,
        final_events
    )

    # --- trajectory clustering visualization ---
    frame_clustering_vis = clustering.draw_clusters(
        frame_vis,
        trajectories,
        clusters
    )
    clustering_results = clustering.cluster_statistics(clusters)

    cv2.imshow("Final Loitering Analysis", final_loitering_frame)
    cv2.imshow("Trajectory Clustering", frame_clustering_vis)

    print("\n=== FINAL RESULTS ===")

    print(f"Total trajectories: {len(trajectories)}")
    print(f"Clusters: {clustering_results if clustering_results else 0}")
    print(f"Loitering events: {final_events}")

    os.makedirs("output_json", exist_ok=True)
    if heatmap is not None:
        final_events = list(all_events.values())
        DataExporter.export(
            trajectories=trajectories,
            events=final_events,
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
    parser.add_argument("--save-video", action="store_true")

    args = parser.parse_args()

    main(save_video=args.save_video)