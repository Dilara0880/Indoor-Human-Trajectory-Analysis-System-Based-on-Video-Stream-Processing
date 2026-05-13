import { useCallback, useEffect, useMemo, useState } from 'react';
import {
  fetchClusters,
  fetchEvents,
  fetchHeatmap,
  fetchSummary,
  fetchTracks,
  getSourceFrameUrl,
  processVideo,
  uploadAnalysis,
  uploadVideo,
} from './api';
import ClusterLegend from './components/ClusterLegend';
import EventsTable from './components/EventsTable';
import HeatmapView from './components/HeatmapView';
import SummaryCards from './components/SummaryCards';
import TrajectoryView from './components/TrajectoryView';
import UploadAnalysisForm from './components/UploadAnalysisForm';
import UploadVideoForm from './components/UploadVideoForm';
import ViewControls from './components/ViewControls';
import './styles.css';

const INITIAL_VISIBLE_LAYERS = {
  tracks: true,
  heatmap: true,
  events: true,
  clusters: true,
};

function App() {
  const [summary, setSummary] = useState(null);
  const [tracks, setTracks] = useState([]);
  const [events, setEvents] = useState([]);
  const [heatmap, setHeatmap] = useState([]);
  const [clusters, setClusters] = useState([]);
  const [selectedTrackId, setSelectedTrackId] = useState('all');
  const [minTrackPoints, setMinTrackPoints] = useState(0);
  const [visibleLayers, setVisibleLayers] = useState(INITIAL_VISIBLE_LAYERS);
  const [isLoading, setIsLoading] = useState(false);
  const [isUploading, setIsUploading] = useState(false);
  const [isVideoUploading, setIsVideoUploading] = useState(false);
  const [isVideoProcessing, setIsVideoProcessing] = useState(false);
  const [error, setError] = useState('');
  const [uploadMessage, setUploadMessage] = useState('');
  const [videoUploadMessage, setVideoUploadMessage] = useState('');
  const [sourceFrameVersion, setSourceFrameVersion] = useState(() => Date.now());

  const loadData = useCallback(async () => {
    setIsLoading(true);
    setError('');

    try {
      const [summaryData, tracksData, eventsData, heatmapData, clustersData] = await Promise.all([
        fetchSummary(),
        fetchTracks(),
        fetchEvents(),
        fetchHeatmap(),
        fetchClusters(),
      ]);

      setSummary(summaryData);
      setTracks(tracksData.tracks || []);
      setEvents(eventsData.events || []);
      setHeatmap(heatmapData.heatmap || []);
      setClusters(clustersData.clusters || []);
    } catch (err) {
      setError(err.message || 'Failed to load analysis data');
    } finally {
      setIsLoading(false);
    }
  }, []);

  useEffect(() => {
    Promise.resolve().then(loadData);
  }, [loadData]);

  const selectedTrack = useMemo(() => {
    if (selectedTrackId === 'all') {
      return null;
    }

    return tracks.find((track) => String(track.track_id) === selectedTrackId) || null;
  }, [selectedTrackId, tracks]);

  const visibleTracks = useMemo(() => {
    const selectedTracks = selectedTrackId === 'all' ? tracks : selectedTrack ? [selectedTrack] : [];

    return selectedTracks.filter((track) => {
      const trajectoryLength = Array.isArray(track.trajectory) ? track.trajectory.length : 0;
      return trajectoryLength >= minTrackPoints;
    });
  }, [minTrackPoints, selectedTrack, selectedTrackId, tracks]);

  const visibleEvents = useMemo(() => {
    if (selectedTrackId === 'all') {
      return events;
    }

    return events.filter((event) => String(event.track_id) === selectedTrackId);
  }, [events, selectedTrackId]);

  const sourceFrameUrl = useMemo(
    () => getSourceFrameUrl(sourceFrameVersion),
    [sourceFrameVersion],
  );

  function toggleLayer(layerName) {
    setVisibleLayers((currentLayers) => ({
      ...currentLayers,
      [layerName]: !currentLayers[layerName],
    }));
  }

  async function handleUpload(file) {
    setIsUploading(true);
    setError('');
    setUploadMessage('');

    try {
      const result = await uploadAnalysis(file);
      await loadData();
      setSelectedTrackId('all');
      setUploadMessage(
        `${result.message}. Tracks: ${result.tracks_count}, events: ${result.events_count}.`,
      );
      return true;
    } catch (err) {
      setError(err.message || 'Failed to upload analysis file');
      return false;
    } finally {
      setIsUploading(false);
    }
  }

  async function handleVideoUpload(file) {
    setIsVideoUploading(true);
    setError('');
    setVideoUploadMessage('');

    try {
      const result = await uploadVideo(file);
      setSourceFrameVersion(Date.now());
      setVideoUploadMessage(
        `${result.message}. Frame: ${result.frame_index ?? '-'} of ${result.frame_count ?? '-'}.`,
      );
      return true;
    } catch (err) {
      setError(err.message || 'Failed to upload video file');
      return false;
    } finally {
      setIsVideoUploading(false);
    }
  }

  async function handleVideoProcess(file) {
    setIsVideoProcessing(true);
    setError('');
    setVideoUploadMessage('');

    try {
      const result = await processVideo(file);
      await loadData();
      setSelectedTrackId('all');
      setSourceFrameVersion(Date.now());
      setVideoUploadMessage(
        `${result.message}. Tracks: ${result.tracks_count}, clusters: ${result.clusters_count}.`,
      );
      return true;
    } catch (err) {
      setError(err.message || 'Failed to process video file');
      return false;
    } finally {
      setIsVideoProcessing(false);
    }
  }

  return (
    <div className="page">
      <header className="header">
        <div>
          <h1>Indoor Trajectory Analysis</h1>
          <p>Visualization of tracks, events and heatmap data</p>
        </div>
        <div className="upload-panel">
          <UploadAnalysisForm
            isUploading={isUploading}
            message={uploadMessage}
            onUpload={handleUpload}
          />
          <UploadVideoForm
            isProcessing={isVideoProcessing}
            isUploading={isVideoUploading}
            message={videoUploadMessage}
            onProcess={handleVideoProcess}
            onUpload={handleVideoUpload}
          />
        </div>
      </header>

      {error && <div className="error">{error}</div>}
      {isLoading && <div className="status-banner">Loading analysis data...</div>}

      <SummaryCards summary={summary} />

      <ViewControls
        minTrackPoints={minTrackPoints}
        selectedTrackId={selectedTrackId}
        tracks={tracks}
        visibleLayers={visibleLayers}
        onMinTrackPointsChange={setMinTrackPoints}
        onSelectedTrackIdChange={setSelectedTrackId}
        onToggleLayer={toggleLayer}
      />

      <main className="layout">
        <section className="panel panel-trajectory">
          <div className="panel-header">
            <h2>Trajectories</h2>
            <span>
              {visibleLayers.tracks
                ? selectedTrackId === 'all'
                  ? `${visibleTracks.length} tracks`
                  : `ID ${selectedTrackId}, ${visibleTracks.length} tracks`
                : 'tracks hidden'}
            </span>
          </div>
          <TrajectoryView
            boundsTracks={tracks}
            clusters={clusters}
            events={visibleEvents}
            selectedTrackId={selectedTrackId}
            showClusters={visibleLayers.clusters}
            showEvents={visibleLayers.events}
            showTracks={visibleLayers.tracks}
            sourceFrameUrl={sourceFrameUrl}
            tracks={visibleTracks}
          />
          {visibleLayers.clusters && <ClusterLegend clusters={clusters} />}
        </section>

        {visibleLayers.heatmap && (
          <section className="panel panel-heatmap">
            <div className="panel-header">
              <h2>Heatmap</h2>
              <span>{heatmap.length ? `${heatmap.length} x ${heatmap[0]?.length || 0}` : 'No data'}</span>
            </div>
            <HeatmapView heatmap={heatmap} />
          </section>
        )}

        {visibleLayers.events && (
          <section className="panel panel-events">
            <div className="panel-header">
              <h2>Events</h2>
              <span>{visibleEvents.length} rows</span>
            </div>
            <EventsTable events={visibleEvents} />
          </section>
        )}
      </main>
    </div>
  );
}

export default App;
