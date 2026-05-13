import json
from pathlib import Path

from app.core.config import DATA_DIR
from app.services.clustering import ensure_clusters


class VideoAnalysisError(Exception):
    pass


def get_fallback_analysis_file(video_path: Path) -> Path:
    candidates = [
        DATA_DIR / f'{video_path.stem}.json',
        DATA_DIR / 'cropped_test_video.json',
        DATA_DIR / '1.json',
    ]

    for candidate in candidates:
        if candidate.exists():
            return candidate

    raise VideoAnalysisError('No fallback analysis JSON found for video processing')


def process_video(video_path: Path) -> dict:
    # Integration point for Dilara's ML pipeline.
    # Later this function can import/call the real analytics main.py and adapt its output.
    fallback_file = get_fallback_analysis_file(video_path)

    try:
        with fallback_file.open('r', encoding='utf-8') as file:
            data = json.load(file)
    except json.JSONDecodeError as error:
        raise VideoAnalysisError(
            f'Analysis script output is not valid JSON: {error.msg}'
        ) from error

    if not isinstance(data, dict):
        raise VideoAnalysisError('Analysis script output must be a JSON object')

    return ensure_clusters({
        'tracks': data.get('tracks', []),
        'events': data.get('events', []),
        'heatmap': data.get('heatmap', []),
        'clusters': data.get('clusters', []),
    })
