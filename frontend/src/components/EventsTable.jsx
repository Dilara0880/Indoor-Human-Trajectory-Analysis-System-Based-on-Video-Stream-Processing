function formatDuration(duration) {
  const numericDuration = Number(duration);

  if (!Number.isFinite(numericDuration)) {
    return '-';
  }

  return `${numericDuration.toFixed(2)} s`;
}

function EventsTable({ events }) {
  if (!events.length) {
    return <div className="empty-state">No events found</div>;
  }

  return (
    <div className="table-wrapper">
      <table className="events-table">
        <thead>
          <tr>
            <th>Track ID</th>
            <th>Type</th>
            <th>Duration</th>
          </tr>
        </thead>
        <tbody>
          {events.map((event, index) => (
            <tr key={`${event.track_id}-${event.type}-${index}`}>
              <td>{event.track_id}</td>
              <td>{event.type}</td>
              <td>{formatDuration(event.duration)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

export default EventsTable;
