import { useState } from 'react';

function SourceFrameView({ imageUrl }) {
  const [failedImageUrl, setFailedImageUrl] = useState('');
  const isAvailable = Boolean(imageUrl) && failedImageUrl !== imageUrl;

  if (!imageUrl || !isAvailable) {
    return <div className="empty-state">Source frame is not available</div>;
  }

  return (
    <div className="source-frame-view">
      <img
        alt="Source camera frame"
        key={imageUrl}
        src={imageUrl}
        onError={() => setFailedImageUrl(imageUrl)}
      />
    </div>
  );
}

export default SourceFrameView;
