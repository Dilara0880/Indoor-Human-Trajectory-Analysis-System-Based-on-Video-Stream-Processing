class AnalysisValidationError(Exception):
    pass


def validate_analysis_data(data: dict) -> None:
    if not isinstance(data, dict):
        raise AnalysisValidationError('Analysis JSON must be an object')

    tracks = data.get('tracks')

    if not isinstance(tracks, list) or not tracks:
        raise AnalysisValidationError('Field "tracks" must be a non-empty array')

    events = data.get('events')

    if not isinstance(events, list):
        raise AnalysisValidationError('Field "events" must be an array')

    heatmap = data.get('heatmap')

    if not isinstance(heatmap, list) or not heatmap:
        raise AnalysisValidationError('Field "heatmap" must be a non-empty matrix')

    has_non_empty_row = any(isinstance(row, list) and row for row in heatmap)

    if not has_non_empty_row:
        raise AnalysisValidationError('Field "heatmap" must contain at least one non-empty row')
