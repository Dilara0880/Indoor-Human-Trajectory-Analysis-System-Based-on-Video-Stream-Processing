import json
from fastapi import APIRouter, HTTPException, UploadFile, File
from fastapi.responses import FileResponse
from app.core.config import SOURCE_FRAME_FILE, UPLOADS_DIR
from app.services.analysis_validation import (
    AnalysisValidationError,
    validate_analysis_data,
)
from app.services.data_loader import (
    get_clusters,
    get_tracks,
    get_events,
    get_heatmap,
    get_track_by_id,
    save_analysis_data
)
from app.services.analysis_processor import (
    VideoAnalysisError,
    process_video,
)
from app.services.video_processing import (
    VideoProcessingError,
    extract_source_frame,
    save_uploaded_video,
)


router = APIRouter(prefix='/api', tags=['analysis'])


@router.get('/tracks')
def read_tracks():
    return {
        'tracks': get_tracks()
    }


@router.get('/tracks/{track_id}')
def read_track(track_id: int):
    track = get_track_by_id(track_id)

    if track is None:
        raise HTTPException(status_code=404, detail='Track not found')

    return track


@router.get('/events')
def read_events():
    return {
        'events': get_events()
    }


@router.get('/heatmap')
def read_heatmap():
    return {
        'heatmap': get_heatmap()
    }


@router.get('/clusters')
def read_clusters():
    return {
        'clusters': get_clusters()
    }


@router.get('/summary')
def read_summary():
    tracks = get_tracks()
    events = get_events()
    heatmap = get_heatmap()

    trajectory_points_count = sum(
        len(track.get('trajectory', []))
        for track in tracks
    )

    heatmap_rows = len(heatmap)
    heatmap_cols = len(heatmap[0]) if heatmap else 0

    return {
        'tracks_count': len(tracks),
        'events_count': len(events),
        'trajectory_points_count': trajectory_points_count,
        'heatmap_size': {
            'rows': heatmap_rows,
            'cols': heatmap_cols
        }
    }


@router.get('/source-frame')
def read_source_frame():
    if not SOURCE_FRAME_FILE.exists():
        raise HTTPException(status_code=404, detail='Source frame is not available')

    return FileResponse(
        SOURCE_FRAME_FILE,
        media_type='image/jpeg',
        filename='source_frame.jpg'
    )


@router.post('/upload-analysis')
async def upload_analysis(file: UploadFile = File(...)):
    if file.filename is None or not file.filename.lower().endswith('.json'):
        raise HTTPException(status_code=400, detail='Only JSON files are supported')

    try:
        content = await file.read()
        data = json.loads(content.decode('utf-8'))
    except UnicodeDecodeError:
        raise HTTPException(status_code=400, detail='Invalid JSON file: file must be UTF-8 encoded')
    except json.JSONDecodeError as error:
        raise HTTPException(
            status_code=400,
            detail=f'Invalid JSON file: {error.msg} at line {error.lineno}, column {error.colno}'
        )

    try:
        validate_analysis_data(data)
    except AnalysisValidationError as error:
        raise HTTPException(status_code=400, detail=str(error))

    data = save_analysis_data(data)

    return {
        'message': 'Analysis file uploaded successfully',
        'tracks_count': len(data.get('tracks', [])),
        'events_count': len(data.get('events', [])),
        'heatmap_available': bool(data.get('heatmap')),
        'clusters_count': len(data.get('clusters', [])),
    }


@router.post('/upload-video')
async def upload_video(file: UploadFile = File(...)):
    try:
        video_path = await save_uploaded_video(file, UPLOADS_DIR)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    try:
        frame_info = extract_source_frame(video_path, SOURCE_FRAME_FILE)
    except VideoProcessingError as error:
        raise HTTPException(status_code=400, detail=str(error))

    return {
        'message': 'Video uploaded successfully',
        'video_path': str(video_path),
        'source_frame': str(SOURCE_FRAME_FILE),
        'frame_index': frame_info['frame_index'],
        'frame_count': frame_info['frame_count'],
        'fps': frame_info['fps'],
    }


@router.post('/process-video')
async def process_video_endpoint(file: UploadFile = File(...)):
    try:
        video_path = await save_uploaded_video(file, UPLOADS_DIR)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    try:
        frame_info = extract_source_frame(video_path, SOURCE_FRAME_FILE)
    except VideoProcessingError as error:
        raise HTTPException(status_code=400, detail=str(error))

    try:
        data = process_video(video_path)
        validate_analysis_data(data)
    except (VideoAnalysisError, AnalysisValidationError) as error:
        raise HTTPException(status_code=400, detail=str(error))

    data = save_analysis_data(data, source='process-video', video_path=video_path)

    return {
        'message': 'Video processed successfully',
        'video_path': str(video_path),
        'tracks_count': len(data.get('tracks', [])),
        'events_count': len(data.get('events', [])),
        'heatmap_available': bool(data.get('heatmap')),
        'clusters_count': len(data.get('clusters', [])),
        'source_frame': str(SOURCE_FRAME_FILE),
        'frame_index': frame_info['frame_index'],
        'frame_count': frame_info['frame_count'],
        'fps': frame_info['fps'],
    }
