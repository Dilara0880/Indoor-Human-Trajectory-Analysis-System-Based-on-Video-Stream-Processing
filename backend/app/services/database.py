import json
import sqlite3
from datetime import UTC, datetime
from pathlib import Path

from app.core.config import DATABASE_FILE


def get_connection() -> sqlite3.Connection:
    DATABASE_FILE.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DATABASE_FILE)
    connection.row_factory = sqlite3.Row
    return connection


def init_db() -> None:
    with get_connection() as connection:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS analysis_runs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                source TEXT NOT NULL,
                video_path TEXT,
                raw_json TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS tracks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                run_id INTEGER NOT NULL,
                track_id INTEGER NOT NULL,
                points_count INTEGER NOT NULL,
                FOREIGN KEY (run_id) REFERENCES analysis_runs(id)
            );

            CREATE TABLE IF NOT EXISTS trajectory_points (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                run_id INTEGER NOT NULL,
                track_row_id INTEGER NOT NULL,
                track_id INTEGER NOT NULL,
                point_index INTEGER NOT NULL,
                x REAL NOT NULL,
                y REAL NOT NULL,
                t REAL,
                FOREIGN KEY (run_id) REFERENCES analysis_runs(id),
                FOREIGN KEY (track_row_id) REFERENCES tracks(id)
            );

            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                run_id INTEGER NOT NULL,
                track_id INTEGER,
                type TEXT NOT NULL,
                duration REAL,
                x REAL,
                y REAL,
                FOREIGN KEY (run_id) REFERENCES analysis_runs(id)
            );

            CREATE TABLE IF NOT EXISTS heatmap_cells (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                run_id INTEGER NOT NULL,
                row_index INTEGER NOT NULL,
                col_index INTEGER NOT NULL,
                value REAL NOT NULL,
                FOREIGN KEY (run_id) REFERENCES analysis_runs(id)
            );

            CREATE TABLE IF NOT EXISTS clusters (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                run_id INTEGER NOT NULL,
                cluster_id INTEGER NOT NULL,
                tracks_count INTEGER NOT NULL,
                representative_trajectory TEXT NOT NULL,
                FOREIGN KEY (run_id) REFERENCES analysis_runs(id)
            );

            CREATE TABLE IF NOT EXISTS cluster_tracks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                run_id INTEGER NOT NULL,
                cluster_id INTEGER NOT NULL,
                track_id INTEGER NOT NULL,
                FOREIGN KEY (run_id) REFERENCES analysis_runs(id)
            );
            """
        )


def save_analysis_run(data: dict, source: str, video_path: Path | None = None) -> int:
    init_db()

    created_at = datetime.now(UTC).isoformat()

    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO analysis_runs (created_at, source, video_path, raw_json)
            VALUES (?, ?, ?, ?)
            """,
            (
                created_at,
                source,
                str(video_path) if video_path else None,
                json.dumps(data, ensure_ascii=False),
            ),
        )
        run_id = int(cursor.lastrowid)

        for track in data.get('tracks', []):
            trajectory = track.get('trajectory', [])
            track_id = track.get('track_id')
            track_cursor = connection.execute(
                """
                INSERT INTO tracks (run_id, track_id, points_count)
                VALUES (?, ?, ?)
                """,
                (run_id, track_id, len(trajectory)),
            )
            track_row_id = int(track_cursor.lastrowid)

            for point_index, point in enumerate(trajectory):
                connection.execute(
                    """
                    INSERT INTO trajectory_points
                        (run_id, track_row_id, track_id, point_index, x, y, t)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        run_id,
                        track_row_id,
                        track_id,
                        point_index,
                        point.get('x'),
                        point.get('y'),
                        point.get('t'),
                    ),
                )

        for event in data.get('events', []):
            connection.execute(
                """
                INSERT INTO events (run_id, track_id, type, duration, x, y)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    run_id,
                    event.get('track_id'),
                    event.get('type'),
                    event.get('duration'),
                    event.get('x'),
                    event.get('y'),
                ),
            )

        for row_index, row in enumerate(data.get('heatmap', [])):
            for col_index, value in enumerate(row):
                connection.execute(
                    """
                    INSERT INTO heatmap_cells (run_id, row_index, col_index, value)
                    VALUES (?, ?, ?, ?)
                    """,
                    (run_id, row_index, col_index, value),
                )

        for cluster in data.get('clusters', []):
            cluster_id = cluster.get('cluster_id')
            connection.execute(
                """
                INSERT INTO clusters
                    (run_id, cluster_id, tracks_count, representative_trajectory)
                VALUES (?, ?, ?, ?)
                """,
                (
                    run_id,
                    cluster_id,
                    cluster.get('tracks_count', len(cluster.get('track_ids', []))),
                    json.dumps(cluster.get('representative_trajectory', []), ensure_ascii=False),
                ),
            )

            for track_id in cluster.get('track_ids', []):
                connection.execute(
                    """
                    INSERT INTO cluster_tracks (run_id, cluster_id, track_id)
                    VALUES (?, ?, ?)
                    """,
                    (run_id, cluster_id, track_id),
                )

        return run_id


def get_latest_analysis_data() -> dict | None:
    init_db()

    with get_connection() as connection:
        row = connection.execute(
            """
            SELECT raw_json
            FROM analysis_runs
            ORDER BY id DESC
            LIMIT 1
            """
        ).fetchone()

    if row is None:
        return None

    return json.loads(row['raw_json'])
