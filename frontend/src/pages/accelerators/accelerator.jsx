import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import acceleratorsAPI from '../../api/accelerators';
import useRoleCheck from '../../hooks/useRoleCheck';
import ImageRectCropper from '../../components/common/ImageRectCropper';
import '../../styles/pages/accelerators/accelerator.css';

const Accelerator = () => {
  const { region, abbreviation, university, localId } = useParams();
  const navigate = useNavigate();
  const [accelerator, setAccelerator] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [success, setSuccess] = useState(null);
  const [photoUrl, setPhotoUrl] = useState(null);
  const [isEditing, setIsEditing] = useState(false);
  const [editData, setEditData] = useState({});
  const [saveLoading, setSaveLoading] = useState(false);
  const [showCropper, setShowCropper] = useState(false);
  const [tempImage, setTempImage] = useState(null);
  const [cropperLoading, setCropperLoading] = useState(false);

  const { isAdmin, isSuperAdmin, isLoading: roleLoading } = useRoleCheck();
  const canEdit = isAdmin || isSuperAdmin;

  useEffect(() => {
    if (region && abbreviation && university && localId) {
      fetchAccelerator();
    }
  }, [region, abbreviation, university, localId]);

  const fetchAccelerator = async () => {
    try {
      setLoading(true);
      const data = await acceleratorsAPI.getAcceleratorBySlugAndLocalId(region, abbreviation, university, parseInt(localId));
      setAccelerator(data);
      setEditData(data);
      
      const photo = await acceleratorsAPI.loadAcceleratorPhotoWithCache(region, abbreviation, university, parseInt(localId));
      setPhotoUrl(photo);
    } catch (err) {
      console.error('Error fetching accelerator:', err);
      setError('Accelerator not found');
    } finally {
      setLoading(false);
    }
  };

  const handleProgramClick = (programType) => {
    navigate('/create-project', { 
      state: { 
        programType,
        accelerator: accelerator?.university,
        acceleratorId: accelerator?.local_id
      }
    });
  };

  const handleEdit = () => {
    setIsEditing(true);
  };

  const handleCancel = () => {
    setIsEditing(false);
    setEditData(accelerator);
    setError(null);
  };

  const handleSave = async () => {
    try {
      setSaveLoading(true);
      setError(null);
      
      const updatedAccelerator = await acceleratorsAPI.updateAcceleratorBySlugAndLocalId(
        region, abbreviation, university, parseInt(localId), editData
      );
      setAccelerator(updatedAccelerator);
      
      setSuccess('Accelerator updated successfully!');
      setTimeout(() => setSuccess(null), 3000);
      
      setIsEditing(false);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to save accelerator data');
      console.error('Error saving accelerator:', err);
    } finally {
      setSaveLoading(false);
    }
  };

  const handleInputChange = (field, value) => {
    setEditData(prev => ({
      ...prev,
      [field]: value
    }));
  };

  const handleStatusChange = () => {
    setEditData(prev => ({
      ...prev,
      is_active: !prev.is_active
    }));
  };

  const handlePhotoSelect = async (e) => {
    if (!isEditing) return;
    
    const file = e.target.files[0];
    if (!file) return;

    try {
      const dataUrl = await acceleratorsAPI.processAndUploadPhoto(file);
      setTempImage(dataUrl);
      setShowCropper(true);
    } catch (err) {
      setError(err.message);
      console.error('Error processing photo:', err);
    }
  };

  const handleCropSave = async (croppedImage) => {
    try {
      setCropperLoading(true);
      
      await acceleratorsAPI.uploadAcceleratorPhotoBySlugAndLocalId(
        region, abbreviation, university, parseInt(localId), croppedImage
      );
      acceleratorsAPI.clearPhotoCache(region, abbreviation, university, parseInt(localId));
      const newPhotoUrl = await acceleratorsAPI.loadAcceleratorPhotoWithCache(region, abbreviation, university, parseInt(localId), true);
      setPhotoUrl(newPhotoUrl);
      
      setSuccess('Photo uploaded successfully!');
      setTimeout(() => setSuccess(null), 3000);
      
      setShowCropper(false);
      setTempImage(null);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to upload photo');
      console.error('Error uploading photo:', err);
    } finally {
      setCropperLoading(false);
    }
  };

  const handleCancelCrop = () => {
    setShowCropper(false);
    setTempImage(null);
  };

  useEffect(() => {
    return () => {
      if (photoUrl && photoUrl.startsWith('blob:')) {
        URL.revokeObjectURL(photoUrl);
      }
    };
  }, [photoUrl]);

  if (loading || roleLoading) {
    return (
      <div className="profile-loading">
        <div className="loading-spinner"></div>
        <p>Loading accelerator...</p>
      </div>
    );
  }

  if (error && !accelerator) {
    return (
      <div className="profile-error-message">
        <span className="material-icons-sharp">error</span>
        <p>{error || 'Accelerator not found'}</p>
        <button onClick={() => navigate('/accelerators')} className="close-error">
          <span className="material-icons-sharp">arrow_back</span>
          Back to Accelerators
        </button>
      </div>
    );
  }

  if (!accelerator) {
    return (
      <div className="profile-error-message">
        <span className="material-icons-sharp">error</span>
        <p>Accelerator not found</p>
        <button onClick={() => navigate('/accelerators')} className="close-error">
          <span className="material-icons-sharp">arrow_back</span>
          Back to Accelerators
        </button>
      </div>
    );
  }

  return (
    <>
      {success && (
        <div className="profile-success-message">
          <span className="material-icons-sharp">check_circle</span>
          <p>{success}</p>
        </div>
      )}

      {canEdit && !isEditing && (
        <div className="accelerator-admin-controls">
          <button className="profile-edit-btn" onClick={handleEdit}>
            <span className="material-icons-sharp">edit</span>
            Edit
          </button>
        </div>
      )}

      {canEdit && isEditing && (
        <div className="accelerator-admin-controls">
          <button className="profile-save-btn" onClick={handleSave} disabled={saveLoading}>
            <span className="material-icons-sharp">save</span>
            {saveLoading ? 'Saving...' : 'Save'}
          </button>
          <button className="profile-cancel-btn" onClick={handleCancel} disabled={saveLoading}>
            <span className="material-icons-sharp">close</span>
            Cancel
          </button>
        </div>
      )}

      {error && (
        <div className="profile-error-message">
          <span className="material-icons-sharp">error</span>
          <p>{error}</p>
          <button onClick={() => setError(null)} className="close-error">
            <span className="material-icons-sharp">close</span>
          </button>
        </div>
      )}

      <div className="accelerator-photo">
        {isEditing ? (
          <label htmlFor="accelerator-photo-upload" className="accelerator-image-upload-label">
            {photoUrl ? (
              <div className="accelerator-photo-wrapper">
                <img 
                  src={photoUrl} 
                  alt={editData.university}
                  onError={(e) => {
                    e.target.style.display = 'none';
                    if (e.target.nextSibling) {
                      e.target.nextSibling.style.display = 'flex';
                    }
                  }}
                />
                <span className="accelerator-photo-change-overlay">
                  <span className="material-icons-sharp">edit</span>
                </span>
              </div>
            ) : (
              <div className="accelerator-photo-upload-wrapper">
                <div className="accelerator-photo-upload-placeholder">
                  <div className="accelerator-icon-wrapper building-icon">
                    <span className="material-icons-sharp">business_center</span>
                  </div>
                  <div className="accelerator-icon-wrapper edit-icon">
                    <span className="material-icons-sharp">edit</span>
                  </div>
                </div>
              </div>
            )}
          </label>
        ) : (
          <>
            {photoUrl ? (
              <img 
                src={photoUrl} 
                alt={accelerator.university}
                onError={(e) => {
                  e.target.style.display = 'none';
                  if (e.target.nextSibling) {
                    e.target.nextSibling.style.display = 'flex';
                  }
                }}
              />
            ) : null}
            <div className="accelerator-image-placeholder" style={{ display: photoUrl ? 'none' : 'flex' }}>
              <span className="material-icons-sharp">business_center</span>
            </div>
          </>
        )}
        
        {isEditing && (
          <input
            id="accelerator-photo-upload"
            type="file"
            accept="image/*"
            onChange={handlePhotoSelect}
            style={{ display: 'none' }}
          />
        )}
      </div>    
      
      <div className="accelerator-container">
        {isEditing ? (
          <input
            type="text"
            value={editData.university || ''}
            onChange={(e) => handleInputChange('university', e.target.value)}
            className="accelerator-edit-input"
            placeholder="University Name"
          />
        ) : (
          <h2>{accelerator.university}</h2>
        )}
        
        <div className="accelerator-info-row">
          <span className="material-icons-sharp">badge</span>
          <strong>Abbreviation:</strong>
          {isEditing ? (
            <input
              type="text"
              value={editData.abbreviation || ''}
              onChange={(e) => handleInputChange('abbreviation', e.target.value)}
              className="accelerator-edit-input-inline"
              placeholder="Abbreviation"
            />
          ) : (
            <span>{accelerator.abbreviation}</span>
          )}
        </div>
        
        <div className="accelerator-info-row">
          <span className="material-icons-sharp">location_on</span>
          <strong>Region:</strong>
          {isEditing ? (
            <input
              type="text"
              value={editData.region || ''}
              onChange={(e) => handleInputChange('region', e.target.value)}
              className="accelerator-edit-input-inline"
              placeholder="Region"
            />
          ) : (
            <span>{accelerator.region}</span>
          )}
        </div>
        
        <div className="accelerator-info-row">
          <span className="material-icons-sharp">language</span>
          <strong>Website:</strong>
          {isEditing ? (
            <input
              type="url"
              value={editData.website || ''}
              onChange={(e) => handleInputChange('website', e.target.value)}
              className="accelerator-edit-input-inline"
              placeholder="https://example.com"
            />
          ) : (
            accelerator.website ? (
              <a href={accelerator.website} target="_blank" rel="noopener noreferrer">
                {accelerator.website}
              </a>
            ) : (
              <span className="text-muted">Not specified</span>
            )
          )}
        </div>
        
        <div className="accelerator-info-row">
          <span className="material-icons-sharp">place</span>
          <strong>Location:</strong>
          {isEditing ? (
            <input
              type="text"
              value={editData.location || ''}
              onChange={(e) => handleInputChange('location', e.target.value)}
              className="accelerator-edit-input-inline"
              placeholder="City, Country"
            />
          ) : (
            <span>{accelerator.location || <span className="text-muted">Not specified</span>}</span>
          )}
        </div>
        
        <div className="accelerator-description">
          <strong>Description:</strong>
          {isEditing ? (
            <textarea
              value={editData.description || ''}
              onChange={(e) => handleInputChange('description', e.target.value)}
              className="accelerator-edit-textarea"
              placeholder="Description"
              rows="6"
            />
          ) : (
            accelerator.description ? (
              accelerator.description.split('\n').map((paragraph, index) => (
                <p key={index}>{paragraph}</p>
              ))
            ) : (
              <p className="text-muted">No description</p>
            )
          )}
        </div>
        
        <div className="accelerator-status">
          <strong>Status:</strong>
          {isEditing ? (
            <button 
              className={`status-toggle-btn ${editData.is_active ? 'active' : 'inactive'}`}
              onClick={handleStatusChange}
              type="button"
            >
              <span className="material-icons-sharp">
                {editData.is_active ? 'toggle_on' : 'toggle_off'}
              </span>
              {editData.is_active ? 'Active' : 'Inactive'}
            </button>
          ) : (
            <span className={`status-badge ${accelerator.is_active ? 'active' : 'inactive'}`}>
              {accelerator.is_active ? 'Active' : 'Inactive'}
            </span>
          )}
        </div>
      </div>
      
      <div className="accelerator-program">
        <h3>Acceleration Programs</h3>
        <div 
          className="accelerator-program-item" 
          onClick={() => handleProgramClick('research')}
        >
          <div className="program-icon">
            <span className="material-icons-sharp">science</span>
          </div>
          <div className="program-content">
            <h4>Research Project</h4>
            <p>Program for scientific research and development with mentorship from leading professors.</p>
          </div>
        </div>
        <div 
          className="accelerator-program-item" 
          onClick={() => handleProgramClick('applied')}
        >
          <div className="program-icon">
            <span className="material-icons-sharp">engineering</span>
          </div>
          <div className="program-content">
            <h4>Applied Project</h4>
            <p>Practice-oriented programs with the possibility of implementing developments in the real economy sector.</p>
          </div>
        </div>
        <div 
          className="accelerator-program-item" 
          onClick={() => handleProgramClick('business')}
        >
          <div className="program-icon">
            <span className="material-icons-sharp">business_center</span>
          </div>
          <div className="program-content">
            <h4>Business Project</h4>
            <p>Programs for startups with access to investments and the university's business incubator.</p>
          </div>
        </div>
      </div>

      {showCropper && tempImage && (
        <ImageRectCropper
          image={tempImage}
          onSave={handleCropSave}
          onCancel={handleCancelCrop}
          aspect={16/9}
          cropShape="rect"
          loading={cropperLoading}
        />
      )}
    </>
  );
};

export default Accelerator;