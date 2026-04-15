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
  
  const navigate = useNavigate();
  const { isSuperAdmin, isLoading: roleLoading } = useRoleCheck();
  const canManageAccelerators = isSuperAdmin;

  useEffect(() => {
    if (!roleLoading) {
      fetchAccelerators();
    }
  }, [searchTerm, roleLoading]);

  const fetchAccelerators = async () => {
    try {
      setIsLoading(true);
      const activeOnly = !canManageAccelerators;
      const data = await acceleratorsAPI.searchAccelerators(searchTerm || null, 0, 100, activeOnly);
      
      const acceleratorsWithImages = await Promise.all(
        data.map(async (accelerator) => {
          let photoUrl = null;
          
          try {
            if (accelerator.photo_path || accelerator.id) {
              photoUrl = await acceleratorsAPI.loadAcceleratorPhotoWithCache(accelerator.id);
            }
          } catch (err) {
            console.error('Error loading image:', err);
          }
          
          return {
            ...accelerator,
            photoUrl
          };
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

  const handleDelete = async (acceleratorId) => {
    if (!window.confirm('Are you sure you want to delete this accelerator?')) return;
    
    try {
      await acceleratorsAPI.deleteAccelerator(acceleratorId);
      acceleratorsAPI.clearPhotoCache(acceleratorId);
      setAccelerators(prev => prev.filter(acc => acc.id !== acceleratorId));
    } catch (err) {
      console.error('Error deleting accelerator:', err);
      setError('Failed to delete accelerator');
    }
  };

  const handleToggleStatus = async (acceleratorId) => {
    try {
      const updatedAccelerator = await acceleratorsAPI.toggleAcceleratorStatus(acceleratorId);
      setAccelerators(prev => 
        prev.map(acc => 
          acc.id === acceleratorId
            ? { ...acc, is_active: updatedAccelerator.is_active } 
            : acc
        )
      );
    } catch (err) {
      console.error('Error toggling accelerator status:', err);
      setError('Failed to update accelerator status');
    }
  };

  const handleAcceleratorClick = (accelerator) => {
    if (editingAccelerator || isCreating) return;
    navigate(`/accelerator/${accelerator.id}`);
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
    setNewAccelerator(prev => ({
      ...prev,
      [name]: value
    }));
  };

  const handleFileUpload = async (e) => {
    const file = e.target.files[0];
    if (file) {
      try {
        const dataUrl = await acceleratorsAPI.processAndUploadPhoto(file);
        setNewAccelerator(prev => ({
          ...prev,
          photo: file,
          photoPreview: dataUrl
        }));
      } catch (err) {
        setError(err.message);
      }
    }
  };

  const handleCreateAccelerator = async () => {
    try {
      // Валидация
      if (!newAccelerator.abbreviation.trim()) {
        setError('Abbreviation is required');
        return;
      }
      
      if (!newAccelerator.university.trim()) {
        setError('University name is required');
        return;
      }

      if (!newAccelerator.region.trim()) {
        setError('Region is required');
        return;
      }

      // Формируем данные в соответствии со схемой бэкенда
      const acceleratorData = {
        abbreviation: newAccelerator.abbreviation.trim(),
        university: newAccelerator.university.trim(),
        region: newAccelerator.region.trim(),
        description: newAccelerator.description.trim() || null,
        is_active: true
      };

      const createdAccelerator = await acceleratorsAPI.createAccelerator(acceleratorData);

      if (newAccelerator.photo) {
        await acceleratorsAPI.uploadAcceleratorPhoto(createdAccelerator.id, newAccelerator.photo);
        acceleratorsAPI.clearPhotoCache(createdAccelerator.id);
      }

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
      // Валидация
      if (!newAccelerator.abbreviation.trim()) {
        setError('Abbreviation is required');
        return;
      }
      
      if (!newAccelerator.university.trim()) {
        setError('University name is required');
        return;
      }

      if (!newAccelerator.region.trim()) {
        setError('Region is required');
        return;
      }

      // Формируем данные в соответствии со схемой бэкенда
      const acceleratorData = {
        abbreviation: newAccelerator.abbreviation.trim(),
        university: newAccelerator.university.trim(),
        region: newAccelerator.region.trim(),
        description: newAccelerator.description.trim() || null
      };

      await acceleratorsAPI.updateAccelerator(editingAccelerator.id, acceleratorData);

      if (newAccelerator.photo) {
        await acceleratorsAPI.uploadAcceleratorPhoto(editingAccelerator.id, newAccelerator.photo);
        acceleratorsAPI.clearPhotoCache(editingAccelerator.id);
      }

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
        ) : (
          accelerators.map(accelerator => (
            editingAccelerator && editingAccelerator.id === accelerator.id ? (
              <div key={accelerator.id} className="accelerators-card edit-mode">
                <div className="accelerators-card-image">
                  <label htmlFor={`photo-upload-edit-${accelerator.id}`} className="accelerators-image-upload-label">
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
                    id={`photo-upload-edit-${accelerator.id}`}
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
                key={accelerator.id} 
                className="accelerators-card"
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
                          handleToggleStatus(accelerator.id);
                        }}
                      >
                        {accelerator.is_active ? 'Active' : 'Inactive'}
                      </button>
                      <button 
                        className="accelerators-delete-btn" 
                        onClick={(e) => {
                          e.stopPropagation();
                          handleDelete(accelerator.id);
                        }}
                      >
                        <span className="material-icons-sharp">delete</span>
                      </button>
                    </>
                  )}
                </div>
                <div className="accelerators-card-content">
                  <div className="accelerators-info">
                    <h3 className="accelerators-abbreviation">{accelerator.abbreviation}</h3>
                    <h4 className="accelerators-name">{accelerator.university}</h4>
                    {accelerator.region && (
                      <p className="accelerators-region">{accelerator.region}</p>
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