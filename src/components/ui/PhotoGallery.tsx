import React from 'react';

export const PhotoGallery: React.FC<{ images?: string[] }> = ({ images = [] }) => {
  return (
    <div className="grid grid-cols-3 gap-2">
      {images.map((src, i) => (
        <img key={i} src={src} alt={`photo-${i}`} className="w-full h-24 object-cover rounded" />
      ))}
    </div>
  );
};

export default PhotoGallery;
