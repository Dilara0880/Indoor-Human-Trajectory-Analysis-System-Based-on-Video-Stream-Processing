import { useMemo, useState } from 'react';

const SVG_WIDTH = 900;
const SVG_HEIGHT = 520;
const SVG_PADDING = 40;
const SMOOTHING_WINDOW = 5;
const STABLE_WINDOW = 5;
const TRACK_COLORS = [
  '#2563eb',
  '#dc2626',
  '#059669',
  '#d97706',
  '#7c3aed',
  '#0891b2',
  '#be123c',
  '#4d7c0f',
];
const CLUSTER_COLORS = [
  '#2563eb',
  '#f97316',
  '#10b981',
  '#a855f7',
  '#ef4444',
  '#0891b2',
];

function normalizePoint(point) {
  const x = Number(point.x);
  const y = Number(point.y);

  if (!Number.isFinite(x) || !Number.isFinite(y)) {
    return null;
  }

  return { ...point, x, y };
}

function normalizeTrajectory(trajectory = []) {
  return trajectory.map(normalizePoint).filter(Boolean);
}

function collectPoints(tracks) {
  return tracks.flatMap((track) => normalizeTrajectory(track.trajectory));
}

function getBounds(points) {
  if (!points.length) {
    return null;
  }

  return points.reduce(
    (bounds, point) => ({
      minX: Math.min(bounds.minX, point.x),
      maxX: Math.max(bounds.maxX, point.x),
      minY: Math.min(bounds.minY, point.y),
      maxY: Math.max(bounds.maxY, point.y),
    }),
    {
      minX: points[0].x,
      maxX: points[0].x,
      minY: points[0].y,
      maxY: points[0].y,
    },
  );
}

function createScaler(bounds) {
  const sourceWidth = bounds.maxX - bounds.minX || 1;
  const sourceHeight = bounds.maxY - bounds.minY || 1;
  const targetWidth = SVG_WIDTH - SVG_PADDING * 2;
  const targetHeight = SVG_HEIGHT - SVG_PADDING * 2;
  const scale = Math.min(targetWidth / sourceWidth, targetHeight / sourceHeight);
  const scaledWidth = sourceWidth * scale;
  const scaledHeight = sourceHeight * scale;
  const offsetX = (SVG_WIDTH - scaledWidth) / 2 - bounds.minX * scale;
  const offsetY = (SVG_HEIGHT - scaledHeight) / 2 - bounds.minY * scale;

  return (point) => ({
    x: point.x * scale + offsetX,
    y: point.y * scale + offsetY,
  });
}

function pathFromPoints(points) {
  return points
    .map((point, index) => `${index === 0 ? 'M' : 'L'} ${point.x.toFixed(2)} ${point.y.toFixed(2)}`)
    .join(' ');
}

function getDistance(firstPoint, secondPoint) {
  return Math.hypot(firstPoint.x - secondPoint.x, firstPoint.y - secondPoint.y);
}

function getAveragePoint(points) {
  const totals = points.reduce(
    (sum, point) => ({
      x: sum.x + point.x,
      y: sum.y + point.y,
    }),
    { x: 0, y: 0 },
  );

  return {
    x: totals.x / points.length,
    y: totals.y / points.length,
  };
}

function smoothTrajectory(points) {
  if (points.length < 3) {
    return points;
  }

  const radius = Math.floor(SMOOTHING_WINDOW / 2);

  return points.map((point, index) => {
    const startIndex = Math.max(0, index - radius);
    const endIndex = Math.min(points.length, index + radius + 1);
    const smoothedPoint = getAveragePoint(points.slice(startIndex, endIndex));

    return {
      ...point,
      x: smoothedPoint.x,
      y: smoothedPoint.y,
    };
  });
}

function getDefaultTrackColor(trackId) {
  const numericId = Number(trackId);
  const colorIndex = Number.isFinite(numericId)
    ? Math.abs(numericId) % TRACK_COLORS.length
    : 0;

  return TRACK_COLORS[colorIndex];
}

function getClusterColor(clusterId) {
  const numericId = Number(clusterId);
  const colorIndex = Number.isFinite(numericId)
    ? Math.abs(numericId) % CLUSTER_COLORS.length
    : 0;

  return CLUSTER_COLORS[colorIndex];
}

function getTrackClusterMap(clusters) {
  const trackClusterMap = new Map();

  clusters.forEach((cluster) => {
    cluster.track_ids?.forEach((trackId) => {
      trackClusterMap.set(String(trackId), cluster.cluster_id);
    });
  });

  return trackClusterMap;
}

function getLabelPosition(point) {
  const nearRightEdge = point.x > SVG_WIDTH - 120;
  const nearTopEdge = point.y < 30;

  return {
    x: point.x + (nearRightEdge ? -8 : 8),
    y: point.y + (nearTopEdge ? 18 : -8),
    anchor: nearRightEdge ? 'end' : 'start',
  };
}

function formatRange(minValue, maxValue) {
  return `${Math.round(minValue)}..${Math.round(maxValue)}`;
}

function getTrackMidpoint(track) {
  const trajectory = normalizeTrajectory(track.trajectory);

  if (!trajectory.length) {
    return null;
  }

  return trajectory[Math.floor(trajectory.length / 2)];
}

function getStableTrajectoryPoint(track) {
  const trajectory = normalizeTrajectory(track.trajectory);

  if (trajectory.length < 3) {
    return getTrackMidpoint(track);
  }

  const windowSize = Math.min(STABLE_WINDOW, trajectory.length);
  let bestStartIndex = 0;
  let bestMovement = Infinity;

  for (let startIndex = 0; startIndex <= trajectory.length - windowSize; startIndex += 1) {
    const windowPoints = trajectory.slice(startIndex, startIndex + windowSize);
    const movement = windowPoints.reduce((sum, point, index) => {
      if (index === 0) {
        return sum;
      }

      return sum + getDistance(windowPoints[index - 1], point);
    }, 0);

    if (movement < bestMovement) {
      bestMovement = movement;
      bestStartIndex = startIndex;
    }
  }

  if (!Number.isFinite(bestMovement)) {
    return getTrackMidpoint(track);
  }

  return getAveragePoint(trajectory.slice(bestStartIndex, bestStartIndex + windowSize));
}

function getEventPoint(event, track) {
  const eventPoint = normalizePoint(event);

  if (eventPoint) {
    return eventPoint;
  }

  if (!track) {
    return null;
  }

  return getStableTrajectoryPoint(track) || getTrackMidpoint(track);
}

function formatEventDuration(duration) {
  const numericDuration = Number(duration);

  if (!Number.isFinite(numericDuration)) {
    return 'unknown';
  }

  return `${numericDuration.toFixed(2)}s`;
}

function getLoiteringMarkers(events, tracks, scalePoint) {
  const trackById = new Map(tracks.map((track) => [String(track.track_id), track]));

  return events
    .filter((event) => event.type === 'loitering')
    .map((event, index) => {
      const track = trackById.get(String(event.track_id));
      const eventPoint = getEventPoint(event, track);

      if (!eventPoint) {
        return null;
      }

      return {
        event,
        id: `${event.track_id}-${event.type}-${index}`,
        point: scalePoint(eventPoint),
      };
    })
    .filter(Boolean);
}

function TrajectoryView({
  boundsTracks,
  clusters = [],
  events = [],
  selectedTrackId,
  showClusters,
  showEvents,
  showTracks,
  sourceFrameUrl,
  tracks,
}) {
  const [failedFrameUrl, setFailedFrameUrl] = useState('');
  const sourceTracks = boundsTracks?.length ? boundsTracks : tracks;
  const sourcePoints = useMemo(() => collectPoints(sourceTracks), [sourceTracks]);
  const bounds = useMemo(() => getBounds(sourcePoints), [sourcePoints]);
  const scalePoint = useMemo(() => (bounds ? createScaler(bounds) : null), [bounds]);
  const loiteringMarkers = useMemo(
    () => (scalePoint ? getLoiteringMarkers(events, sourceTracks, scalePoint) : []),
    [events, scalePoint, sourceTracks],
  );
  const trackClusterMap = useMemo(() => getTrackClusterMap(clusters), [clusters]);
  const isSourceFrameAvailable = Boolean(sourceFrameUrl) && failedFrameUrl !== sourceFrameUrl;
  const gridLines = useMemo(
    () => Array.from({ length: 6 }, (_, index) => (index * SVG_WIDTH) / 5),
    [],
  );

  if (!bounds || !scalePoint) {
    return <div className="empty-state">No trajectory data</div>;
  }

  return (
    <div className="trajectory-view">
      <svg
        className="trajectory-svg"
        role="img"
        viewBox={`0 0 ${SVG_WIDTH} ${SVG_HEIGHT}`}
        aria-label="Scaled people movement trajectories"
      >
        <rect x="0" y="0" width={SVG_WIDTH} height={SVG_HEIGHT} className="canvas-bg" />

        {isSourceFrameAvailable ? (
          <image
            className="trajectory-source-frame"
            height={SVG_HEIGHT}
            href={sourceFrameUrl}
            preserveAspectRatio="xMidYMid slice"
            width={SVG_WIDTH}
            x="0"
            y="0"
            onError={() => setFailedFrameUrl(sourceFrameUrl)}
          />
        ) : (
          <>
            {gridLines.map((position) => (
              <g className="trajectory-grid" key={position}>
                <line x1={position} x2={position} y1="0" y2={SVG_HEIGHT} />
                <line x1="0" x2={SVG_WIDTH} y1={(position * SVG_HEIGHT) / SVG_WIDTH} y2={(position * SVG_HEIGHT) / SVG_WIDTH} />
              </g>
            ))}
            <text
              className="trajectory-frame-message"
              textAnchor="middle"
              x={SVG_WIDTH / 2}
              y={SVG_HEIGHT / 2}
            >
              Source frame is not available
            </text>
          </>
        )}

        {showTracks && tracks.map((track) => {
          const originalPoints = normalizeTrajectory(track.trajectory);

          if (!originalPoints.length) {
            return null;
          }

          const points = smoothTrajectory(originalPoints).map(scalePoint);
          const firstPoint = points[0];
          const lastPoint = points[points.length - 1];
          const label = getLabelPosition(firstPoint);
          const clusterId = trackClusterMap.get(String(track.track_id));
          const trackColor = showClusters && clusterId !== undefined
            ? getClusterColor(clusterId)
            : getDefaultTrackColor(track.track_id);
          const isSingleTrack = selectedTrackId !== 'all';

          return (
            <g className="trajectory-track" key={track.track_id}>
              <title>{`Track ${track.track_id}, points: ${points.length}`}</title>
              {points.length > 1 && (
                <path
                  className={isSingleTrack ? 'trajectory-line trajectory-line-selected' : 'trajectory-line'}
                  d={pathFromPoints(points)}
                  style={{ stroke: trackColor }}
                />
              )}
              <circle cx={firstPoint.x} cy={firstPoint.y} r="5" className="trajectory-start" />
              <circle cx={lastPoint.x} cy={lastPoint.y} r="5" className="trajectory-end" />
              <text
                className="track-label"
                textAnchor={label.anchor}
                x={label.x}
                y={label.y}
              >
                ID {track.track_id}
              </text>
            </g>
          );
        })}

        {showEvents && loiteringMarkers.map((marker) => (
          <g className="loitering-marker" key={marker.id}>
            <title>{`loitering, ID ${marker.event.track_id}, duration ${formatEventDuration(marker.event.duration)}`}</title>
            <circle cx={marker.point.x} cy={marker.point.y} r="10" />
            <text
              className="loitering-marker-letter"
              textAnchor="middle"
              x={marker.point.x}
              y={marker.point.y + 4}
            >
              L
            </text>
            <text
              className="loitering-marker-label"
              x={marker.point.x + 14}
              y={marker.point.y - 12}
            >
              ID {marker.event.track_id}
            </text>
          </g>
        ))}
      </svg>

      <div className="trajectory-footer">
        <span>x: {formatRange(bounds.minX, bounds.maxX)}</span>
        <span>y: {formatRange(bounds.minY, bounds.maxY)}</span>
        <span>{selectedTrackId === 'all' ? 'all tracks' : `selected ID ${selectedTrackId}`}</span>
      </div>
    </div>
  );
}

export default TrajectoryView;
