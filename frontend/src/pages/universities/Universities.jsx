import React, { useState, useEffect, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import universitiesAPI from '../../api/universities';
import useRoleCheck from '../../hooks/useRoleCheck';
import '../../styles/pages/universities/universities.css';

const Universities = () => {
  const [universities, setUniversities] = useState([]);
  const [searchTerm, setSearchTerm] = useState('');
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState(null);
  const [success, setSuccess] = useState(null);
  const [isCreating, setIsCreating] = useState(false);
  const [editingUniversity, setEditingUniversity] = useState(null);
  const [newUniversity, setNewUniversity] = useState({
    name: '',
    abbreviation: '',
    region: '',
    city: '',
    description: '',
    website: '',
    location: '',
    photo: null,
    photoPreview: null,
    logo: null,
    logoPreview: null
  });
  const [showInactive, setShowInactive] = useState(false);
  
  const photoInputRef = useRef(null);
  const logoInputRef = useRef(null);
  const editPhotoInputRef = useRef(null);
  const editLogoInputRef = useRef(null);
  
  const navigate = useNavigate();
  const { isSuperAdmin, isLoading: roleLoading } = useRoleCheck();
  const canManageUniversities = isSuperAdmin;

  useEffect(() => {
    if (!roleLoading) {
      fetchUniversities();
    }
  }, [searchTerm, roleLoading, showInactive]);

  const fetchUniversities = async () => {
    try {
      setIsLoading(true);
      
      let isActive = null;
      if (!canManageUniversities) {
        isActive = true;
      } else if (showInactive === false) {
        isActive = true;
      } else {
        isActive = null;
      }
      
      const data = await universitiesAPI.getUniversities(0, 100, isActive);
      
      const filteredData = searchTerm 
        ? data.filter(uni => 
            uni.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
            uni.region?.toLowerCase().includes(searchTerm.toLowerCase()) ||
            uni.slug.toLowerCase().includes(searchTerm.toLowerCase())
          )
        : data;
      
      const universitiesWithImages = await Promise.all(
        filteredData.map(async (university) => {
          let photoUrl = null;
          let logoUrl = null;
          try {
            [photoUrl, logoUrl] = await Promise.all([
              universitiesAPI.loadUniversityPhotoWithCache(university.slug),
              universitiesAPI.loadUniversityLogoWithCache(university.slug)
            ]);
          } catch (err) {
            console.error('Error loading images:', err);
          }
          return { ...university, photoUrl, logoUrl };
        })
      );
      
      setUniversities(universitiesWithImages);
      setError(null);
    } catch (err) {
      console.error('Error fetching universities:', err);
      setError('Failed to load universities');
    } finally {
      setIsLoading(false);
    }
  };

  const handleDelete = async (university) => {
    if (!window.confirm('Are you sure you want to delete this university?')) return;
    
    try {
      await universitiesAPI.deleteUniversity(university.slug);
      universitiesAPI.clearCache(university.slug);
      setSuccess('University deleted successfully!');
      setTimeout(() => setSuccess(null), 3000);
      await fetchUniversities();
    } catch (err) {
      console.error('Error deleting university:', err);
      setError('Failed to delete university');
    }
  };

  const handleToggleStatus = async (university) => {
    try {
      const updatedUniversity = await universitiesAPI.updateUniversity(university.slug, {
        is_active: !university.is_active
      });
      setUniversities(prev => 
        prev.map(uni => 
          uni.slug === university.slug
            ? { ...uni, is_active: updatedUniversity.is_active } 
            : uni
        )
      );
      setSuccess(`University ${updatedUniversity.is_active ? 'activated' : 'deactivated'} successfully!`);
      setTimeout(() => setSuccess(null), 3000);
    } catch (err) {
      console.error('Error toggling university status:', err);
      setError('Failed to update university status');
    }
  };

  const handleUniversityClick = (university) => {
    if (editingUniversity || isCreating) return;
    navigate(`/university/${university.slug}`);
  };

  const handleCreateClick = () => {
    setIsCreating(true);
    setEditingUniversity(null);
    setNewUniversity({
      name: '',
      abbreviation: '',
      region: '',
      city: '',
      description: '',
      website: '',
      location: '',
      photo: null,
      photoPreview: null,
      logo: null,
      logoPreview: null
    });
  };

  const handleEditClick = (university, e) => {
    e.stopPropagation();
    setEditingUniversity(university);
    setIsCreating(false);
    setNewUniversity({
      name: university.name || '',
      abbreviation: university.abbreviation || '',
      region: university.region || '',
      city: university.city || '',
      description: university.description || '',
      website: university.website || '',
      location: university.location || '',
      photo: null,
      photoPreview: university.photoUrl,
      logo: null,
      logoPreview: university.logoUrl
    });
  };

  const handleCancelEdit = () => {
    setEditingUniversity(null);
    resetNewUniversity();
  };

  const handleCancelCreate = () => {
    setIsCreating(false);
    resetNewUniversity();
  };

  const resetNewUniversity = () => {
    setNewUniversity({
      name: '',
      abbreviation: '',
      region: '',
      city: '',
      description: '',
      website: '',
      location: '',
      photo: null,
      photoPreview: null,
      logo: null,
      logoPreview: null
    });
  };

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setNewUniversity(prev => ({ ...prev, [name]: value }));
  };

  const handleFileUpload = (e, type = 'photo') => {
    const file = e.target.files[0];
    if (file) {
      const reader = new FileReader();
      reader.onloadend = () => {
        if (type === 'photo') {
          setNewUniversity(prev => ({ 
            ...prev, 
            photo: file, 
            photoPreview: reader.result 
          }));
        } else {
          setNewUniversity(prev => ({ 
            ...prev, 
            logo: file, 
            logoPreview: reader.result 
          }));
        }
      };
      reader.readAsDataURL(file);
    }
  };

  // Обработчики для клика по кнопке редактирования фото/лого
  const handlePhotoEditClick = (e, mode) => {
    e.stopPropagation();
    if (mode === 'create') {
      photoInputRef.current?.click();
    } else {
      editPhotoInputRef.current?.click();
    }
  };

  const handleLogoEditClick = (e, mode) => {
    e.stopPropagation();
    if (mode === 'create') {
      logoInputRef.current?.click();
    } else {
      editLogoInputRef.current?.click();
    }
  };

  const handleCreateUniversity = async () => {
    try {
      if (!newUniversity.name.trim()) { 
        setError('University name is required'); 
        return; 
      }

      const universityData = {
        name: newUniversity.name.trim(),
        abbreviation: newUniversity.abbreviation.trim() || null,
        region: newUniversity.region.trim() || null,
        city: newUniversity.city.trim() || null,
        description: newUniversity.description.trim() || null,
        website: newUniversity.website.trim() || null,
        location: newUniversity.location.trim() || null,
        is_active: false
      };

      const createdUniversity = await universitiesAPI.createUniversity(universityData);

      if (newUniversity.photo) {
        await universitiesAPI.uploadUniversityPhoto(createdUniversity.slug, newUniversity.photo);
      }
      if (newUniversity.logo) {
        await universitiesAPI.uploadUniversityLogo(createdUniversity.slug, newUniversity.logo);
      }
      
      if (newUniversity.photo || newUniversity.logo) {
        universitiesAPI.clearCache(createdUniversity.slug);
      }

      setSuccess('University created successfully!');
      setTimeout(() => setSuccess(null), 3000);
      await fetchUniversities();
      setIsCreating(false);
      setError(null);
    } catch (err) {
      console.error('Error creating university:', err);
      setError(err.response?.data?.detail || 'Failed to create university');
    }
  };

  const handleUpdateUniversity = async () => {
    try {
      if (!newUniversity.name.trim()) { 
        setError('University name is required'); 
        return; 
      }

      const universityData = {
        name: newUniversity.name.trim(),
        abbreviation: newUniversity.abbreviation.trim() || null,
        region: newUniversity.region.trim() || null,
        city: newUniversity.city.trim() || null,
        description: newUniversity.description.trim() || null,
        website: newUniversity.website.trim() || null,
        location: newUniversity.location.trim() || null
      };

      await universitiesAPI.updateUniversity(editingUniversity.slug, universityData);

      if (newUniversity.photo) {
        await universitiesAPI.uploadUniversityPhoto(editingUniversity.slug, newUniversity.photo);
      }
      if (newUniversity.logo) {
        await universitiesAPI.uploadUniversityLogo(editingUniversity.slug, newUniversity.logo);
      }
      
      if (newUniversity.photo || newUniversity.logo) {
        universitiesAPI.clearCache(editingUniversity.slug);
      }

      setSuccess('University updated successfully!');
      setTimeout(() => setSuccess(null), 3000);
      await fetchUniversities();
      setEditingUniversity(null);
      setError(null);
    } catch (err) {
      console.error('Error updating university:', err);
      setError(err.response?.data?.detail || 'Failed to update university');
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
    <div className="universities-container">
      <div className="universities-header">
        <h2>Universities</h2>
        <div className="universities-search-box">
          <span className="material-icons-sharp">search</span>
          <input 
            type="text" 
            placeholder="Search universities..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
          />
        </div>
      </div>

      {canManageUniversities && (
        <div className="universities-filter">
          <label className="filter-checkbox">
            <input 
              type="checkbox" 
              checked={showInactive} 
              onChange={(e) => setShowInactive(e.target.checked)} 
            />
            <span>Show all universities (including inactive)</span>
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

      <div className="universities-cards">
        {canManageUniversities && (
          isCreating ? (
            <div className="universities-card create-mode">
              <div className="universities-card-images">
                <div className="universities-card-image">
                  {/* Photo - только отображение, не кликабельно */}
                  {newUniversity.photoPreview ? (
                    <div className="universities-photo-wrapper">
                      <img src={newUniversity.photoPreview} alt="Preview" />
                    </div>
                  ) : (
                    <div className="universities-photo-upload-wrapper">
                      <div className="universities-photo-upload-placeholder">
                        <span className="material-icons-sharp">account_balance</span>
                      </div>
                    </div>
                  )}
                  
                  {/* Скрытый input для фото */}
                  <input
                    ref={photoInputRef}
                    type="file"
                    accept="image/*"
                    onChange={(e) => handleFileUpload(e, 'photo')}
                    hidden
                  />
                  
                  {/* Logo */}
                  <div className="universities-card-logo">
                    {newUniversity.logoPreview ? (
                      <div className="universities-logo-wrapper">
                        <img src={newUniversity.logoPreview} alt="Logo Preview" />
                      </div>
                    ) : (
                      <div className="universities-logo-upload-wrapper">
                        <span className="material-icons-sharp">account_balance</span>
                      </div>
                    )}
                    
                    {/* Скрытый input для лого */}
                    <input
                      ref={logoInputRef}
                      type="file"
                      accept="image/*"
                      onChange={(e) => handleFileUpload(e, 'logo')}
                      hidden
                    />
                  </div>
                </div>
              </div>
              
              <div className="universities-card-content">
                <div className="universities-info">
                  <div className="universities-edit-photo-buttons">
                    <button 
                      className="universities-photo-edit-btn"
                      onClick={(e) => handlePhotoEditClick(e, 'create')}
                    >
                      <span className="material-icons-sharp">add_a_photo</span>
                      <span>Add Photo</span>
                    </button>
                    <button 
                      className="universities-photo-edit-btn"
                      onClick={(e) => handleLogoEditClick(e, 'create')}
                    >
                      <span className="material-icons-sharp">add</span>
                      <span>Add Logo</span>
                    </button>
                  </div>
                  
                  <input
                    type="text"
                    name="name"
                    placeholder="University Name *"
                    value={newUniversity.name}
                    onChange={handleInputChange}
                    className="universities-input"
                    required
                  />
                  <input
                    type="text"
                    name="abbreviation"
                    placeholder="Abbreviation *"
                    value={newUniversity.abbreviation}
                    onChange={handleInputChange}
                    className="universities-input"
                  />
                  <input
                    type="text"
                    name="region"
                    placeholder="Region *"
                    value={newUniversity.region}
                    onChange={handleInputChange}
                    className="universities-input"
                  />
                  <input
                    type="text"
                    name="city"
                    placeholder="City *"
                    value={newUniversity.city}
                    onChange={handleInputChange}
                    className="universities-input"
                    required
                  />
                  <input
                    type="text"
                    name="location"
                    placeholder="Location (Address)"
                    value={newUniversity.location}
                    onChange={handleInputChange}
                    className="universities-input"
                  />
                  <input
                    type="url"
                    name="website"
                    placeholder="Website URL"
                    value={newUniversity.website}
                    onChange={handleInputChange}
                    className="universities-input"
                  />
                  <textarea
                    name="description"
                    placeholder="Description (optional)"
                    value={newUniversity.description}
                    onChange={handleInputChange}
                    className="universities-textarea"
                    rows="2"
                  />
                </div>
                
                <div className="universities-actions">
                  <button className="universities-cancel-btn" onClick={handleCancelCreate}>
                    <span className="material-icons-sharp">close</span>
                  </button>
                  <button className="universities-confirm-btn success" onClick={handleCreateUniversity}>
                    <span className="material-icons-sharp">check</span>
                  </button>
                </div>
              </div>
            </div>
          ) : (
            <div className="universities-card add-new" onClick={handleCreateClick}>
              <div className="universities-add-content">
                <span className="material-icons-sharp">add_circle</span>
                <h3>Add New University</h3>
                <p>Register a new university</p>
              </div>
            </div>
          )
        )}

        {isLoading ? (
          <div className="profile-loading">
            <div className="loading-spinner"></div>
            <p>Loading universities...</p>
          </div>
        ) : universities.length === 0 ? (
          <div className="universities-empty">
            <span className="material-icons-sharp">info</span>
            <p>No universities found</p>
          </div>
        ) : (
          universities.map(university => (
            editingUniversity && editingUniversity.slug === university.slug ? (
              <div key={university.slug} className="universities-card edit-mode">
                <div className="universities-card-images">
                  <div className="universities-card-image">
                    {/* Photo - только отображение, не кликабельно */}
                    {newUniversity.photoPreview ? (
                      <div className="universities-photo-wrapper">
                        <img src={newUniversity.photoPreview} alt="Preview" />
                      </div>
                    ) : (
                      <div className="universities-photo-upload-wrapper">
                        <div className="universities-photo-upload-placeholder">
                          <span className="material-icons-sharp">account_balance</span>
                        </div>
                      </div>
                    )}
                    
                    {/* Скрытый input для фото */}
                    <input
                      ref={editPhotoInputRef}
                      type="file"
                      accept="image/*"
                      onChange={(e) => handleFileUpload(e, 'photo')}
                      hidden
                    />
                    
                    {/* Logo */}
                    <div className="universities-card-logo">
                      {newUniversity.logoPreview ? (
                        <div className="universities-logo-wrapper">
                          <img src={newUniversity.logoPreview} alt="Logo Preview" />
                        </div>
                      ) : (
                        <div className="universities-logo-upload-wrapper">
                          <span className="material-icons-sharp">account_balance</span>
                        </div>
                      )}
                      
                      {/* Скрытый input для лого */}
                      <input
                        ref={editLogoInputRef}
                        type="file"
                        accept="image/*"
                        onChange={(e) => handleFileUpload(e, 'logo')}
                        hidden
                      />
                    </div>
                  </div>
                </div>
                
                <div className="universities-card-content">
                  <div className="universities-info">
                    <div className="universities-edit-photo-buttons">
                      <button 
                        className="universities-photo-edit-btn"
                        onClick={(e) => handlePhotoEditClick(e, 'edit')}
                      >
                        <span className="material-icons-sharp">add_a_photo</span>
                        <span>Change Photo</span>
                      </button>
                      <button 
                        className="universities-photo-edit-btn"
                        onClick={(e) => handleLogoEditClick(e, 'edit')}
                      >
                        <span className="material-icons-sharp">add</span>
                        <span>Change Logo</span>
                      </button>
                    </div>
                    
                    <input
                      type="text"
                      name="name"
                      placeholder="University Name *"
                      value={newUniversity.name}
                      onChange={handleInputChange}
                      className="universities-input"
                      required
                    />
                    <input
                      type="text"
                      name="abbreviation"
                      placeholder="Abbreviation *"
                      value={newUniversity.abbreviation}
                      onChange={handleInputChange}
                      className="universities-input"
                    />
                    <input
                      type="text"
                      name="region"
                      placeholder="Region *"
                      value={newUniversity.region}
                      onChange={handleInputChange}
                      className="universities-input"
                    />
                    <input
                      type="text"
                      name="city"
                      placeholder="City *"
                      value={newUniversity.city}
                      onChange={handleInputChange}
                      className="universities-input"
                      required
                    />
                    <input
                      type="text"
                      name="location"
                      placeholder="Location (Address)"
                      value={newUniversity.location}
                      onChange={handleInputChange}
                      className="universities-input"
                    />
                    <input
                      type="url"
                      name="website"
                      placeholder="Website URL"
                      value={newUniversity.website}
                      onChange={handleInputChange}
                      className="universities-input"
                    />
                    <textarea
                      name="description"
                      placeholder="Description"
                      value={newUniversity.description}
                      onChange={handleInputChange}
                      className="universities-textarea"
                      rows="2"
                    />
                  </div>
                  
                  <div className="universities-actions">
                    <button className="universities-cancel-btn" onClick={handleCancelEdit}>
                      <span className="material-icons-sharp">close</span>
                    </button>
                    <button className="universities-confirm-btn success" onClick={handleUpdateUniversity}>
                      <span className="material-icons-sharp">check</span>
                    </button>
                  </div>
                </div>
              </div>
            ) : (
              <div 
                key={university.slug} 
                className={`universities-card ${!university.is_active && canManageUniversities ? 'inactive' : ''}`}
                onClick={() => handleUniversityClick(university)}
              >
                <div className="universities-card-images">
                  <div className="universities-card-image">
                    {university.photoUrl ? (
                      <img 
                        src={university.photoUrl} 
                        alt={university.name}
                        onError={(e) => {
                          e.target.style.display = 'none';
                          if (e.target.nextSibling) {
                            e.target.nextSibling.style.display = 'flex';
                          }
                        }}
                      />
                    ) : null}
                    <div className="universities-image-placeholder" style={{ display: university.photoUrl ? 'none' : 'flex' }}>
                      <span className="material-icons-sharp">account_balance</span>
                    </div>
                    {!university.is_active && canManageUniversities && (
                      <div className="universities-inactive-overlay">
                        <span className="material-icons-sharp">visibility_off</span>
                        <span>Inactive</span>
                      </div>
                    )}
                    
                    <div className="universities-card-logo-overlay">
                      {university.logoUrl ? (
                        <img src={university.logoUrl} alt={`${university.name} logo`} />
                      ) : (
                        <div className="universities-logo-placeholder-small">
                          <span className="material-icons-sharp">account_balance</span>
                        </div>
                      )}
                    </div>
                  </div>
                  
                  {canManageUniversities && (
                    <>
                      <button 
                        className="universities-edit-btn" 
                        onClick={(e) => handleEditClick(university, e)}
                      >
                        <span className="material-icons-sharp">edit</span>
                      </button>
                      <button 
                        className={`universities-status-badge ${university.is_active ? 'success' : 'danger'}`}
                        onClick={(e) => {
                          e.stopPropagation();
                          handleToggleStatus(university);
                        }}
                      >
                        {university.is_active ? 'Active' : 'Inactive'}
                      </button>
                      <button 
                        className="universities-delete-btn" 
                        onClick={(e) => {
                          e.stopPropagation();
                          handleDelete(university);
                        }}
                      >
                        <span className="material-icons-sharp">delete</span>
                      </button>
                    </>
                  )}
                </div>
                
                <div className="universities-card-content">
                  <div className="universities-info">
                    <h3 className="universities-name">{university.name}</h3>
                    {university.region && (
                      <p className="universities-region">
                        <span className="material-icons-sharp">location_on</span>
                        {university.region}
                      </p>
                    )}
                    {university.city && (
                      <p className="universities-city">
                        <span className="material-icons-sharp">location_city</span>
                        {university.city}
                      </p>
                    )}
                    {university.location && (
                      <p className="universities-location">
                        <span className="material-icons-sharp">place</span>
                        {university.location}
                      </p>
                    )}
                    {university.description && (
                      <p className="universities-description">{university.description}</p>
                    )}
                    <div className="universities-slug">
                      <span className="material-icons-sharp">link</span>
                      <span className="universities-slug-text">{university.slug}</span>
                    </div>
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

export default Universities;