const LAYER_CONTROLS = [
  { key: 'tracks', label: 'Show tracks' },
  { key: 'heatmap', label: 'Show heatmap' },
  { key: 'events', label: 'Show events' },
  { key: 'clusters', label: 'Show clusters' },
];

const MIN_POINT_OPTIONS = [0, 5, 10, 20];

function ViewControls({
  minTrackPoints,
  selectedTrackId,
  tracks,
  visibleLayers,
  onMinTrackPointsChange,
  onSelectedTrackIdChange,
  onToggleLayer,
}) {
  const trackIds = tracks
    .map((track) => track.track_id)
    .sort((firstId, secondId) => Number(firstId) - Number(secondId));

  return (
    <section className="controls-panel" aria-label="Visualization controls">
      <label className="track-select">
        <span>Track ID</span>
        <select
          disabled={!trackIds.length}
          value={selectedTrackId}
          onChange={(event) => onSelectedTrackIdChange(event.target.value)}
        >
          <option value="all">All tracks</option>
          {trackIds.map((trackId) => (
            <option key={trackId} value={String(trackId)}>
              {trackId}
            </option>
          ))}
        </select>
      </label>

      <label className="track-select">
        <span>Min points</span>
        <select
          value={minTrackPoints}
          onChange={(event) => onMinTrackPointsChange(Number(event.target.value))}
        >
          {MIN_POINT_OPTIONS.map((pointsCount) => (
            <option key={pointsCount} value={pointsCount}>
              {pointsCount}
            </option>
          ))}
        </select>
      </label>

      <div className="layer-toggles">
        {LAYER_CONTROLS.map((control) => (
          <label className="toggle" key={control.key}>
            <input
              checked={visibleLayers[control.key]}
              type="checkbox"
              onChange={() => onToggleLayer(control.key)}
            />
            <span>{control.label}</span>
          </label>
        ))}
      </div>
    </section>
  );
}

export default ViewControls;
