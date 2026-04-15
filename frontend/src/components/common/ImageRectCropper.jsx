import { useState, useCallback, useEffect } from 'react';
import Cropper from 'react-easy-crop';
import getCroppedImg from '../../utils/cropImage';
import '../../styles/components/common/ImageRectCropper.css';

const ImageRectCropper = ({ 
  image, 
  onSave, 
  onCancel, 
  aspect = 16/9,
  cropShape = 'rect',
  loading = false 
}) => {
  const [crop, setCrop] = useState({ x: 0, y: 0 });
  const [zoom, setZoom] = useState(1);
  const [rotation, setRotation] = useState(0);
  const [croppedAreaPixels, setCroppedAreaPixels] = useState(null);

  useEffect(() => {
    const slider = document.querySelector('.rotate-slider');
    if (slider) {
      const percent = (rotation / 360) * 100;
      slider.style.setProperty('--rotation-percent', `${percent}%`);
    }
  }, [rotation]);

  const onCropComplete = useCallback((croppedArea, croppedAreaPixels) => {
    setCroppedAreaPixels(croppedAreaPixels);
  }, []);

  const handleCropAndUpload = async () => {
    if (!image || !croppedAreaPixels) return;
    
    try {
      const croppedImage = await getCroppedImg(image, croppedAreaPixels, rotation);
      await onSave(croppedImage);
    } catch (error) {
      console.error('Error cropping image:', error);
    }
  };

  const handleRotateLeft = () => {
    setRotation((prevRotation) => (prevRotation - 15 + 360) % 360);
  };

  const handleRotateRight = () => {
    setRotation((prevRotation) => (prevRotation + 15) % 360);
  };

  const handleRotateRange = (e) => {
    setRotation(parseInt(e.target.value));
  };

  const handleResetRotation = () => {
    setRotation(0);
  };

  const handleZoomIn = () => {
    setZoom(prev => Math.min(3, prev + 0.1));
  };

  const handleZoomOut = () => {
    setZoom(prev => Math.max(1, prev - 0.1));
  };

  const handleResetZoom = () => {
    setZoom(1);
  };

  return (
    <div className="cropper-modal-overlay">
      <div className="cropper-modal">
        <div className="cropper-header">
          <h3>Crop Accelerator Photo</h3>
          <button className="cropper-close-btn" onClick={onCancel}>
            <span className="material-icons-sharp">close</span>
          </button>
        </div>
        
        <div className="cropper-container">
          <Cropper
            image={image}
            crop={crop}
            zoom={zoom}
            rotation={rotation}
            aspect={aspect}
            onCropChange={setCrop}
            onZoomChange={setZoom}
            onRotationChange={setRotation}
            onCropComplete={onCropComplete}
            cropShape={cropShape}
            showGrid={true}
            zoomWithScroll={true}
            zoomSpeed={1.2}
            initialCroppedAreaPercentages={null}
            objectFit="horizontal-cover"
          />
        </div>
        
        <div className="cropper-footer">
          <div className="controls-group">
            <div className="zoom-controls">
              <button 
                className="control-btn"
                onClick={handleZoomOut}
                title="Zoom Out"
              >
                <span className="material-icons-sharp">zoom_out</span>
              </button>
              <span className="control-value zoom-value">{Math.round(zoom * 100)}%</span>
              <button 
                className="control-btn"
                onClick={handleZoomIn}
                title="Zoom In"
              >
                <span className="material-icons-sharp">zoom_in</span>
              </button>
              <button 
                className="control-btn reset-btn"
                onClick={handleResetZoom}
                title="Reset Zoom"
              >
                <span className="material-icons-sharp">center_focus_strong</span>
              </button>
            </div>
            
            <div className="rotate-controls">
              <button 
                className="control-btn"
                onClick={handleRotateLeft}
                title="Rotate Left 15°"
              >
                <span className="material-icons-sharp">rotate_left</span>
              </button>
              
              <div className="rotate-slider-container">
                <input
                  type="range"
                  min="0"
                  max="360"
                  step="1"
                  value={rotation}
                  onChange={handleRotateRange}
                  className="rotate-slider"
                  title="Rotation Angle"
                />
                <span className="control-value rotate-value">{rotation}°</span>
              </div>
              
              <button 
                className="control-btn"
                onClick={handleRotateRight}
                title="Rotate Right 15°"
              >
                <span className="material-icons-sharp">rotate_right</span>
              </button>
              
              <button 
                className="control-btn reset-btn"
                onClick={handleResetRotation}
                title="Reset Rotation"
              >
                <span className="material-icons-sharp">refresh</span>
              </button>
            </div>
          </div>
          
          <div className="action-buttons">
            <button className="cropper-cancel-btn" onClick={onCancel}>
              Cancel
            </button>
            <button 
              className="cropper-upload-btn" 
              onClick={handleCropAndUpload} 
              disabled={loading}
            >
              {loading ? 'Uploading...' : 'Upload'}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

export default ImageRectCropper;