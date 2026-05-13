from pathlib import Path

from fastapi import UploadFile


SUPPORTED_VIDEO_EXTENSIONS = {'.mp4', '.avi', '.mov'}
SOURCE_VIDEO_NAME = 'source_video'
UPLOAD_CHUNK_SIZE = 1024 * 1024


class VideoProcessingError(Exception):
    pass


def get_video_extension(filename: str | None) -> str:
    if not filename:
        raise ValueError('Video filename is required')

    extension = Path(filename).suffix.lower()

    if extension not in SUPPORTED_VIDEO_EXTENSIONS:
        supported_extensions = ', '.join(sorted(SUPPORTED_VIDEO_EXTENSIONS))
        raise ValueError(f'Unsupported video format. Supported formats: {supported_extensions}')

    return extension


async def save_uploaded_video(file: UploadFile, uploads_dir: Path) -> Path:
    extension = get_video_extension(file.filename)
    uploads_dir.mkdir(parents=True, exist_ok=True)

    for existing_file in uploads_dir.glob(f'{SOURCE_VIDEO_NAME}.*'):
        existing_file.unlink()

    target_path = uploads_dir / f'{SOURCE_VIDEO_NAME}{extension}'

    with target_path.open('wb') as destination:
        while chunk := await file.read(UPLOAD_CHUNK_SIZE):
            destination.write(chunk)

    return target_path


def extract_source_frame(video_path: Path, frame_path: Path) -> dict:
    try:
        import cv2
    except ImportError as error:
        raise VideoProcessingError('OpenCV is not installed. Install opencv-python.') from error

    capture = cv2.VideoCapture(str(video_path))

    try:
        if not capture.isOpened():
            raise VideoProcessingError('Failed to open video file')

        frame_count = int(capture.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
        fps = capture.get(cv2.CAP_PROP_FPS) or 0
        frame_indexes = []

        if fps > 0:
            target_frame = int(fps * 1.0)

            if frame_count <= 0 or target_frame < frame_count:
                frame_indexes.append(target_frame)

        frame_indexes.append(0)

        selected_frame = None
        selected_frame_index = None

        for frame_index in frame_indexes:
            capture.set(cv2.CAP_PROP_POS_FRAMES, frame_index)
            success, frame = capture.read()

            if success and frame is not None:
                selected_frame = frame
                selected_frame_index = frame_index
                break

        if selected_frame is None:
            raise VideoProcessingError('Failed to extract frame from video')

        frame_path.parent.mkdir(parents=True, exist_ok=True)

        if not cv2.imwrite(str(frame_path), selected_frame):
            raise VideoProcessingError('Failed to save source frame')

        return {
            'frame_index': selected_frame_index,
            'frame_path': str(frame_path),
            'frame_count': frame_count,
            'fps': fps,
        }
    finally:
        capture.release()
