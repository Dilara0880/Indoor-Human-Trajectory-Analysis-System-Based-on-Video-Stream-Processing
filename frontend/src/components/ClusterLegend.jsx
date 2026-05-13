function ClusterLegend({ clusters }) {
  if (!clusters.length) {
    return <div className="cluster-empty">No clusters found</div>;
  }

  return (
    <div className="cluster-legend" aria-label="Route clusters">
      {clusters.map((cluster) => (
        <div className="cluster-item" key={cluster.cluster_id}>
          <span
            className="cluster-swatch"
            style={{ background: `var(--cluster-${cluster.cluster_id % 6})` }}
          />
          <span>Cluster {cluster.cluster_id}</span>
          <strong>{cluster.tracks_count} tracks</strong>
        </div>
      ))}
    </div>
  );
}

export default ClusterLegend;
