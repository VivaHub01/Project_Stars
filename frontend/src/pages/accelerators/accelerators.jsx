import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import acceleratorsAPI from '../../api/accelerators';
import useRoleCheck from '../../hooks/useRoleCheck';
import '../../styles/pages/accelerators/accelerators.css';

const Accelerators = () => {
  const [accelerators, setAccelerators] = useState([]);
  const [searchTerm, setSearchTerm] = useState('');
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState(null);
  const [success, setSuccess] = useState(null);
  const [isCreating, setIsCreating] = useState(false);
  const [editingAccelerator, setEditingAccelerator] = useState(null);
  const [newAccelerator, setNewAccelerator] = useState({
    university: '',
    abbreviation: '',
    region: '',
    description: '',
    photo: null,
    photoPreview: null
  });
  const [showInactive, setShowInactive] = useState(false);
  
  const navigate = useNavigate();
  const { isSuperAdmin, isLoading: roleLoading } = useRoleCheck();
  const canManageAccelerators = isSuperAdmin;

  useEffect(() => {
    if (!roleLoading) {
      fetchAccelerators();
    }
  }, [searchTerm, roleLoading, showInactive]);

  const fetchAccelerators = async () => {
    try {
      setIsLoading(true);
      
      let isActive = null;
      if (!canManageAccelerators) {
        isActive = true;
      } else if (showInactive === false) {
        isActive = true;
      } else {
        isActive = null;
      }
      
      const data = await acceleratorsAPI.searchAccelerators(searchTerm || null, 0, 100, isActive);
      
      const acceleratorsWithImages = await Promise.all(
        data.map(async (accelerator) => {
          let photoUrl = null;
          try {
            photoUrl = await acceleratorsAPI.loadAcceleratorPhotoWithCache(
              accelerator.region, 
              accelerator.abbreviation, 
              accelerator.university, 
              accelerator.local_id
            );
          } catch (err) {
            console.error('Error loading image:', err);
          }
          return { ...accelerator, photoUrl };
        })
      );
      
      setAccelerators(acceleratorsWithImages);
      setError(null);
    } catch (err) {
      console.error('Error fetching accelerators:', err);
      setError('Failed to load accelerators');
    } finally {
      setIsLoading(false);
    }
  };

  const handleDelete = async (accelerator) => {
    if (!window.confirm('Are you sure you want to delete this accelerator?')) return;
    
    try {
      await acceleratorsAPI.deleteAcceleratorBySlugAndLocalId(
        accelerator.region, 
        accelerator.abbreviation, 
        accelerator.university, 
        accelerator.local_id
      );
      acceleratorsAPI.clearPhotoCache(accelerator.region, accelerator.abbreviation, accelerator.university, accelerator.local_id);
      setSuccess('Accelerator deleted successfully!');
      setTimeout(() => setSuccess(null), 3000);
      await fetchAccelerators();
    } catch (err) {
      console.error('Error deleting accelerator:', err);
      setError('Failed to delete accelerator');
    }
  };

  const handleToggleStatus = async (accelerator) => {
    try {
      const updatedAccelerator = await acceleratorsAPI.toggleAcceleratorStatusBySlugAndLocalId(
        accelerator.region, 
        accelerator.abbreviation, 
        accelerator.university, 
        accelerator.local_id
      );
      setAccelerators(prev => 
        prev.map(acc => 
          acc.local_id === accelerator.local_id && 
          acc.region === accelerator.region && 
          acc.abbreviation === accelerator.abbreviation && 
          acc.university === accelerator.university
            ? { ...acc, is_active: updatedAccelerator.is_active } 
            : acc
        )
      );
      setSuccess(`Accelerator ${updatedAccelerator.is_active ? 'activated' : 'deactivated'} successfully!`);
      setTimeout(() => setSuccess(null), 3000);
    } catch (err) {
      console.error('Error toggling accelerator status:', err);
      setError('Failed to update accelerator status');
    }
  };

  const handleAcceleratorClick = (accelerator) => {
    if (editingAccelerator || isCreating) return;
    navigate(`/accelerator/${accelerator.region}/${accelerator.abbreviation}/${accelerator.university}/${accelerator.local_id}`);
  };

  const handleCreateClick = () => {
    setIsCreating(true);
    setEditingAccelerator(null);
    setNewAccelerator({
      university: '',
      abbreviation: '',
      region: '',
      description: '',
      photo: null,
      photoPreview: null
    });
  };

  const handleEditClick = (accelerator, e) => {
    e.stopPropagation();
    setEditingAccelerator(accelerator);
    setIsCreating(false);
    setNewAccelerator({
      university: accelerator.university || '',
      abbreviation: accelerator.abbreviation || '',
      region: accelerator.region || '',
      description: accelerator.description || '',
      photo: null,
      photoPreview: accelerator.photoUrl
    });
  };

  const handleCancelEdit = () => {
    setEditingAccelerator(null);
    setNewAccelerator({
      university: '',
      abbreviation: '',
      region: '',
      description: '',
      photo: null,
      photoPreview: null
    });
  };

  const handleCancelCreate = () => {
    setIsCreating(false);
    setNewAccelerator({
      university: '',
      abbreviation: '',
      region: '',
      description: '',
      photo: null,
      photoPreview: null
    });
  };

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setNewAccelerator(prev => ({ ...prev, [name]: value }));
  };

  const handleFileUpload = async (e) => {
    const file = e.target.files[0];
    if (file) {
      try {
        const dataUrl = await acceleratorsAPI.processAndUploadPhoto(file);
        setNewAccelerator(prev => ({ ...prev, photo: file, photoPreview: dataUrl }));
      } catch (err) {
        setError(err.message);
      }
    }
  };

  const handleCreateAccelerator = async () => {
    try {
      if (!newAccelerator.abbreviation.trim()) { setError('Abbreviation is required'); return; }
      if (!newAccelerator.university.trim()) { setError('University name is required'); return; }
      if (!newAccelerator.region.trim()) { setError('Region is required'); return; }

      const acceleratorData = {
        abbreviation: newAccelerator.abbreviation.trim(),
        university: newAccelerator.university.trim(),
        region: newAccelerator.region.trim(),
        description: newAccelerator.description.trim() || null,
        is_active: false
      };

      const createdAccelerator = await acceleratorsAPI.createAccelerator(acceleratorData);

      if (newAccelerator.photo) {
        await acceleratorsAPI.uploadAcceleratorPhotoBySlugAndLocalId(
          createdAccelerator.region, 
          createdAccelerator.abbreviation, 
          createdAccelerator.university, 
          createdAccelerator.local_id, 
          newAccelerator.photo
        );
        acceleratorsAPI.clearPhotoCache(
          createdAccelerator.region, 
          createdAccelerator.abbreviation, 
          createdAccelerator.university, 
          createdAccelerator.local_id
        );
      }

      setSuccess('Accelerator created successfully!');
      setTimeout(() => setSuccess(null), 3000);
      await fetchAccelerators();
      setIsCreating(false);
      setError(null);
    } catch (err) {
      console.error('Error creating accelerator:', err);
      setError(err.response?.data?.detail || 'Failed to create accelerator');
    }
  };

  const handleUpdateAccelerator = async () => {
    try {
      if (!newAccelerator.abbreviation.trim()) { setError('Abbreviation is required'); return; }
      if (!newAccelerator.university.trim()) { setError('University name is required'); return; }
      if (!newAccelerator.region.trim()) { setError('Region is required'); return; }

      const acceleratorData = {
        abbreviation: newAccelerator.abbreviation.trim(),
        university: newAccelerator.university.trim(),
        region: newAccelerator.region.trim(),
        description: newAccelerator.description.trim() || null
      };

      await acceleratorsAPI.updateAcceleratorBySlugAndLocalId(
        editingAccelerator.region,
        editingAccelerator.abbreviation,
        editingAccelerator.university,
        editingAccelerator.local_id,
        acceleratorData
      );

      if (newAccelerator.photo) {
        await acceleratorsAPI.uploadAcceleratorPhotoBySlugAndLocalId(
          editingAccelerator.region,
          editingAccelerator.abbreviation,
          editingAccelerator.university,
          editingAccelerator.local_id,
          newAccelerator.photo
        );
        acceleratorsAPI.clearPhotoCache(
          editingAccelerator.region,
          editingAccelerator.abbreviation,
          editingAccelerator.university,
          editingAccelerator.local_id
        );
      }

      setSuccess('Accelerator updated successfully!');
      setTimeout(() => setSuccess(null), 3000);
      await fetchAccelerators();
      setEditingAccelerator(null);
      setError(null);
    } catch (err) {
      console.error('Error updating accelerator:', err);
      setError(err.response?.data?.detail || 'Failed to update accelerator');
    }
  };

  if (roleLoading) {
    return (
      <div className="profile-loading">
        <div className="loading-spinner"></div>
        <p>Loading user permissions...</p>
      </div>
    );
  }

  return (
    <div className="accelerators-container">
      <div className="accelerators-header">
        <h2>Accelerators</h2>
        <div className="accelerators-search-box">
          <span className="material-icons-sharp">search</span>
          <input 
            type="text" 
            placeholder="Search accelerators..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
          />
        </div>
      </div>

      {canManageAccelerators && (
        <div className="accelerators-filter">
          <label className="filter-checkbox">
            <input 
              type="checkbox" 
              checked={showInactive} 
              onChange={(e) => setShowInactive(e.target.checked)} 
            />
            <span>Show all accelerators (including inactive)</span>
          </label>
        </div>
      )}

      {success && (
        <div className="profile-success-message">
          <span className="material-icons-sharp">check_circle</span>
          <p>{success}</p>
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

      <div className="accelerators-cards">
        {canManageAccelerators && (
          isCreating ? (
            <div className="accelerators-card create-mode">
              <div className="accelerators-card-image">
                <label htmlFor="photo-upload-create" className="accelerators-image-upload-label">
                  {newAccelerator.photoPreview ? (
                    <div className="accelerators-photo-wrapper">
                      <img src={newAccelerator.photoPreview} alt="Preview" />
                      <span className="accelerators-photo-change-overlay">
                        <span className="material-icons-sharp">edit</span>
                      </span>
                    </div>
                  ) : (
                    <div className="accelerators-photo-upload-wrapper">
                      <div className="accelerators-photo-upload-placeholder">
                        <div className="accelerators-icon-wrapper building-icon">
                          <span className="material-icons-sharp">business_center</span>
                        </div>
                        <div className="accelerators-icon-wrapper edit-icon">
                          <span className="material-icons-sharp">edit</span>
                        </div>
                      </div>
                    </div>
                  )}
                </label>
                <input
                  id="photo-upload-create"
                  type="file"
                  accept="image/*"
                  onChange={handleFileUpload}
                  hidden
                />
              </div>
              
              <div className="accelerators-card-content">
                <div className="accelerators-info">
                  <input
                    type="text"
                    name="abbreviation"
                    placeholder="Abbreviation *"
                    value={newAccelerator.abbreviation}
                    onChange={handleInputChange}
                    className="accelerators-input"
                    required
                  />
                  <input
                    type="text"
                    name="university"
                    placeholder="University Name *"
                    value={newAccelerator.university}
                    onChange={handleInputChange}
                    className="accelerators-input"
                    required
                  />
                  <input
                    type="text"
                    name="region"
                    placeholder="Region *"
                    value={newAccelerator.region}
                    onChange={handleInputChange}
                    className="accelerators-input"
                    required
                  />
                  <textarea
                    name="description"
                    placeholder="Description (optional)"
                    value={newAccelerator.description}
                    onChange={handleInputChange}
                    className="accelerators-textarea"
                    rows="2"
                  />
                </div>
                
                <div className="accelerators-actions">
                  <button className="accelerators-cancel-btn" onClick={handleCancelCreate}>
                    <span className="material-icons-sharp">close</span>
                  </button>
                  <button className="accelerators-confirm-btn success" onClick={handleCreateAccelerator}>
                    <span className="material-icons-sharp">check</span>
                  </button>
                </div>
              </div>
            </div>
          ) : (
            <div className="accelerators-card add-new" onClick={handleCreateClick}>
              <div className="accelerators-add-content">
                <span className="material-icons-sharp">add_circle</span>
                <h3>Add New Accelerator</h3>
                <p>Create a new accelerator program</p>
              </div>
            </div>
          )
        )}

        {isLoading ? (
          <div className="profile-loading">
            <div className="loading-spinner"></div>
            <p>Loading accelerators...</p>
          </div>
        ) : accelerators.length === 0 ? (
          <div className="accelerators-empty">
            <span className="material-icons-sharp">info</span>
            <p>No accelerators found</p>
          </div>
        ) : (
          accelerators.map(accelerator => (
            editingAccelerator && 
            editingAccelerator.local_id === accelerator.local_id &&
            editingAccelerator.region === accelerator.region &&
            editingAccelerator.abbreviation === accelerator.abbreviation &&
            editingAccelerator.university === accelerator.university ? (
              <div key={`${accelerator.region}-${accelerator.abbreviation}-${accelerator.university}-${accelerator.local_id}`} className="accelerators-card edit-mode">
                <div className="accelerators-card-image">
                  <label htmlFor={`photo-upload-edit-${accelerator.local_id}`} className="accelerators-image-upload-label">
                    {newAccelerator.photoPreview ? (
                      <div className="accelerators-photo-wrapper">
                        <img src={newAccelerator.photoPreview} alt="Preview" />
                        <span className="accelerators-photo-change-overlay">
                          <span className="material-icons-sharp">edit</span>
                        </span>
                      </div>
                    ) : (
                      <div className="accelerators-photo-upload-wrapper">
                        <div className="accelerators-photo-upload-placeholder">
                          <div className="accelerators-icon-wrapper building-icon">
                            <span className="material-icons-sharp">business_center</span>
                          </div>
                          <div className="accelerators-icon-wrapper edit-icon">
                            <span className="material-icons-sharp">edit</span>
                          </div>
                        </div>
                      </div>
                    )}
                  </label>
                  <input
                    id={`photo-upload-edit-${accelerator.local_id}`}
                    type="file"
                    accept="image/*"
                    onChange={handleFileUpload}
                    hidden
                  />
                </div>
                
                <div className="accelerators-card-content">
                  <div className="accelerators-info">
                    <input
                      type="text"
                      name="abbreviation"
                      placeholder="Abbreviation *"
                      value={newAccelerator.abbreviation}
                      onChange={handleInputChange}
                      className="accelerators-input"
                      required
                    />
                    <input
                      type="text"
                      name="university"
                      placeholder="University Name *"
                      value={newAccelerator.university}
                      onChange={handleInputChange}
                      className="accelerators-input"
                      required
                    />
                    <input
                      type="text"
                      name="region"
                      placeholder="Region *"
                      value={newAccelerator.region}
                      onChange={handleInputChange}
                      className="accelerators-input"
                      required
                    />
                    <textarea
                      name="description"
                      placeholder="Description (optional)"
                      value={newAccelerator.description}
                      onChange={handleInputChange}
                      className="accelerators-textarea"
                      rows="2"
                    />
                  </div>
                  
                  <div className="accelerators-actions">
                    <button className="accelerators-cancel-btn" onClick={handleCancelEdit}>
                      <span className="material-icons-sharp">close</span>
                    </button>
                    <button className="accelerators-confirm-btn success" onClick={handleUpdateAccelerator}>
                      <span className="material-icons-sharp">check</span>
                    </button>
                  </div>
                </div>
              </div>
            ) : (
              <div 
                key={`${accelerator.region}-${accelerator.abbreviation}-${accelerator.university}-${accelerator.local_id}`} 
                className={`accelerators-card ${!accelerator.is_active && canManageAccelerators ? 'inactive' : ''}`}
                onClick={() => handleAcceleratorClick(accelerator)}
              >
                <div className="accelerators-card-image">
                  {accelerator.photoUrl ? (
                    <img 
                      src={accelerator.photoUrl} 
                      alt={accelerator.university}
                      onError={(e) => {
                        e.target.style.display = 'none';
                        if (e.target.nextSibling) {
                          e.target.nextSibling.style.display = 'flex';
                        }
                      }}
                    />
                  ) : null}
                  <div className="accelerators-image-placeholder" style={{ display: accelerator.photoUrl ? 'none' : 'flex' }}>
                    <span className="material-icons-sharp">business_center</span>
                  </div>
                  {!accelerator.is_active && canManageAccelerators && (
                    <div className="accelerators-inactive-overlay">
                      <span className="material-icons-sharp">visibility_off</span>
                      <span>Inactive</span>
                    </div>
                  )}
                  {canManageAccelerators && (
                    <>
                      <button 
                        className="accelerators-edit-btn" 
                        onClick={(e) => handleEditClick(accelerator, e)}
                      >
                        <span className="material-icons-sharp">edit</span>
                      </button>
                      <button 
                        className={`accelerators-status-badge ${accelerator.is_active ? 'success' : 'danger'}`}
                        onClick={(e) => {
                          e.stopPropagation();
                          handleToggleStatus(accelerator);
                        }}
                      >
                        {accelerator.is_active ? 'Active' : 'Inactive'}
                      </button>
                      <button 
                        className="accelerators-delete-btn" 
                        onClick={(e) => {
                          e.stopPropagation();
                          handleDelete(accelerator);
                        }}
                      >
                        <span className="material-icons-sharp">delete</span>
                      </button>
                    </>
                  )}
                </div>
                <div className="accelerators-card-content">
                  <div className="accelerators-info">
                    <div className="accelerators-badge">
                      <span className="material-icons-sharp">tag</span>
                      <span>{accelerator.local_id}</span>
                    </div>
                    <h3 className="accelerators-abbreviation">{accelerator.abbreviation}</h3>
                    <h4 className="accelerators-name">{accelerator.university}</h4>
                    {accelerator.region && (
                      <p className="accelerators-region">
                        <span className="material-icons-sharp">location_on</span>
                        {accelerator.region}
                      </p>
                    )}
                    {accelerator.description && (
                      <p className="accelerators-description">{accelerator.description}</p>
                    )}
                  </div>
                </div>
              </div>
            )
          ))
        )}
      </div>
    </div>
  );
};

export default Accelerators;