import json
from app.core.config import DATA_FILE
from app.services.clustering import ensure_clusters
from app.services.database import get_latest_analysis_data, save_analysis_run


def load_analysis_data() -> dict:
    database_data = get_latest_analysis_data()

    if database_data is not None:
        return ensure_clusters(database_data)

    if not DATA_FILE.exists():
        raise FileNotFoundError(f'Data file not found: {DATA_FILE}')

    with DATA_FILE.open('r', encoding='utf-8') as file:
        data = json.load(file)

    return ensure_clusters(data)


def save_analysis_data(data: dict, source: str = 'upload-analysis', video_path=None) -> dict:
    data = ensure_clusters(data)
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)

    with DATA_FILE.open('w', encoding='utf-8') as file:
        json.dump(data, file, ensure_ascii=False, indent=2)

    save_analysis_run(data, source=source, video_path=video_path)

    return data


def get_tracks() -> list[dict]:
    data = load_analysis_data()
    return data.get('tracks', [])


def get_events() -> list[dict]:
    data = load_analysis_data()
    return data.get('events', [])


def get_heatmap() -> list[list[float]]:
    data = load_analysis_data()
    return data.get('heatmap', [])


def get_clusters() -> list[dict]:
    data = load_analysis_data()
    return data.get('clusters', [])


def get_track_by_id(track_id: int) -> dict | None:
    tracks = get_tracks()

    for track in tracks:
        if track.get('track_id') == track_id:
            return track

    return None
