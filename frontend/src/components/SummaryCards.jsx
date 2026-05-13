function SummaryCards({ summary }) {
  const heatmapSize = summary
    ? `${summary.heatmap_size.rows} x ${summary.heatmap_size.cols}`
    : '-';

  const cards = [
    {
      label: 'Tracks',
      value: summary ? summary.tracks_count : '-',
    },
    {
      label: 'Events',
      value: summary ? summary.events_count : '-',
    },
    {
      label: 'Trajectory points',
      value: summary ? summary.trajectory_points_count : '-',
    },
    {
      label: 'Heatmap size',
      value: heatmapSize,
    },
  ];

  return (
    <section className="cards">
      {cards.map((card) => (
        <div className="card" key={card.label}>
          <span>{card.label}</span>
          <strong>{card.value}</strong>
        </div>
      ))}
    </section>
  );
}

export default SummaryCards;
