import React, { useState, useEffect, useCallback, useRef } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import projectsAPI from '../../api/projects';
import usersAPI from '../../api/users';
import '../../styles/pages/projects/project.css';

const Project = () => {
    const { projectId } = useParams();
    const navigate = useNavigate();
    const [activeTab, setActiveTab] = useState('overview');
    const [project, setProject] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);
    const [success, setSuccess] = useState(null);
    const [isEditingName, setIsEditingName] = useState(false);
    const [projectName, setProjectName] = useState('');
    const [isEditingDescription, setIsEditingDescription] = useState(false);
    const [projectDescription, setProjectDescription] = useState('');
    const [teamMembers, setTeamMembers] = useState([]);
    const [newMemberQuery, setNewMemberQuery] = useState('');
    const [searchResults, setSearchResults] = useState([]);
    const [searchLoading, setSearchLoading] = useState(false);
    const [showDropdown, setShowDropdown] = useState(false);
    const [addingMember, setAddingMember] = useState(false);
    const [stages, setStages] = useState([]);
    const [supervisor, setSupervisor] = useState(null);
    const searchRef = useRef(null);

    const fetchProject = useCallback(async () => {
        try {
            setLoading(true);
            const data = await projectsAPI.getProject(projectId);
            setProject(data);
            setProjectName(data.name);
            setProjectDescription(data.description || '');
            
            const membersData = await projectsAPI.getTeamMembers(projectId);
            const sorted = [...membersData].sort((a, b) => {
                if (a.role === 'leader') return -1;
                if (b.role === 'leader') return 1;
                return 0;
            });
            setTeamMembers(sorted);
            
            if (data.accelerator && data.accelerator.length > 0) {
                const stagesData = data.accelerator.map(stage => ({
                    id: stage.id,
                    name: stage.name,
                    status: stage.status || 'pending',
                    order: stage.order,
                    description: stage.description,
                    requires_supervisor_review: stage.requires_supervisor_review,
                    questions: stage.questions || []
                }));
                setStages(stagesData);
            } else if (data.stage_progress && data.stage_progress.length > 0) {
                const stagesData = data.stage_progress.map(sp => ({
                    id: sp.stage_id,
                    name: sp.stage_name || `Stage ${sp.stage_id}`,
                    status: sp.status,
                    order: sp.stage_id
                }));
                setStages(stagesData);
            } else {
                setStages([]);
            }
            
            if (data.supervisor_id) {
                try {
                    const userData = await usersAPI.getUser(data.supervisor_id);
                    setSupervisor(userData);
                } catch (err) {
                    console.error('Error fetching supervisor:', err);
                    setSupervisor({ 
                        id: data.supervisor_id, 
                        email: 'supervisor@example.com', 
                        name: 'Supervisor' 
                    });
                }
            }
        } catch (err) {
            console.error('Error fetching project:', err);
            setError('Failed to load project');
        } finally {
            setLoading(false);
        }
    }, [projectId]);

    useEffect(() => {
        fetchProject();
    }, [fetchProject]);

    useEffect(() => {
        const handleClickOutside = (event) => {
            if (searchRef.current && !searchRef.current.contains(event.target)) {
                setShowDropdown(false);
            }
        };
        document.addEventListener('mousedown', handleClickOutside);
        return () => document.removeEventListener('mousedown', handleClickOutside);
    }, []);

    const handleSearchUsers = async (query) => {
        setNewMemberQuery(query);
        if (query.length < 2) {
            setSearchResults([]);
            setShowDropdown(false);
            return;
        }
        
        try {
            setSearchLoading(true);
            const data = await usersAPI.searchUsers(query);
            
            const notInTeam = data.filter(user => 
                !teamMembers.some(member => member.user_id === user.id)
            );
            
            setSearchResults(notInTeam.slice(0, 5));
            setShowDropdown(notInTeam.length > 0);
        } catch (err) {
            console.error('Error searching users:', err);
            setSearchResults([]);
            setShowDropdown(false);
        } finally {
            setSearchLoading(false);
        }
    };

    const handleSelectUser = (user) => {
        setNewMemberQuery('');
        setShowDropdown(false);
        setSearchResults([]);
        handleAddMember(user.email);
    };

    const handleAddMember = async (email) => {
        const emailToAdd = email || newMemberQuery;
        if (!emailToAdd.trim()) return;
        
        try {
            setAddingMember(true);
            await projectsAPI.addTeamMember(projectId, { user_email: emailToAdd.trim(), role: 'member' });
            setNewMemberQuery('');
            setSearchResults([]);
            setShowDropdown(false);
            const membersData = await projectsAPI.getTeamMembers(projectId);
            const sorted = [...membersData].sort((a, b) => {
                if (a.role === 'leader') return -1;
                if (b.role === 'leader') return 1;
                return 0;
            });
            setTeamMembers(sorted);
            setSuccess('Team member added!');
            setTimeout(() => setSuccess(null), 3000);
        } catch (err) {
            setError(err.response?.data?.detail || 'Failed to add member');
            setTimeout(() => setError(null), 3000);
        } finally {
            setAddingMember(false);
        }
    };

    const handleRemoveMember = async (userEmail) => {
        try {
            await projectsAPI.removeTeamMember(projectId, userEmail);
            const membersData = await projectsAPI.getTeamMembers(projectId);
            const sorted = [...membersData].sort((a, b) => {
                if (a.role === 'leader') return -1;
                if (b.role === 'leader') return 1;
                return 0;
            });
            setTeamMembers(sorted);
            setSuccess('Team member removed!');
            setTimeout(() => setSuccess(null), 3000);
        } catch (err) {
            setError(err.response?.data?.detail || 'Failed to remove member');
            setTimeout(() => setError(null), 3000);
        }
    };

    const handleStartEditName = () => {
        setProjectName(project.name);
        setIsEditingName(true);
    };

    const handleSaveName = async () => {
        if (!projectName.trim()) return;
        try {
            await projectsAPI.updateProject(projectId, { name: projectName.trim() });
            setProject(prev => ({ ...prev, name: projectName.trim() }));
            setIsEditingName(false);
            setSuccess('Project name updated!');
            setTimeout(() => setSuccess(null), 3000);
        } catch (err) {
            setError('Failed to rename project');
            setTimeout(() => setError(null), 3000);
        }
    };

    const handleStartEditDescription = () => {
        setProjectDescription(project.description || '');
        setIsEditingDescription(true);
    };

    const handleSaveDescription = async () => {
        try {
            await projectsAPI.updateProject(projectId, { description: projectDescription.trim() || null });
            setProject(prev => ({ ...prev, description: projectDescription.trim() || null }));
            setIsEditingDescription(false);
            setSuccess('Description updated!');
            setTimeout(() => setSuccess(null), 3000);
        } catch (err) {
            setError('Failed to update description');
            setTimeout(() => setError(null), 3000);
        }
    };

    const getCompletedStages = () => {
        return stages.filter(s => s.status === 'completed' || s.status === 'approved').length;
    };

    const getProgressPercent = () => {
        if (stages.length === 0) return 0;
        return Math.round((getCompletedStages() / stages.length) * 100);
    };

    const getStageStatusClass = (status) => {
        const classes = {
            pending: 'pending',
            in_progress: 'active',
            awaiting_review: 'review',
            approved: 'completed',
            completed: 'completed',
            rejected: 'rejected'
        };
        return classes[status] || 'pending';
    };

    const getStageStatusIcon = (status) => {
        const icons = {
            pending: 'radio_button_unchecked',
            in_progress: 'play_circle',
            awaiting_review: 'hourglass_empty',
            approved: 'check_circle',
            completed: 'check_circle',
            rejected: 'cancel'
        };
        return icons[status] || 'help';
    };

    const formatUserName = (user) => {
        if (user.name) {
            let fullName = '';
            if (user.surname) fullName += user.surname + ' ';
            fullName += user.name;
            if (user.patronymic) fullName += ' ' + user.patronymic;
            return fullName.trim();
        }
        return user.email.split('@')[0];
    };

    if (loading) {
        return (
            <div className="profile-loading">
                <div className="loading-spinner"></div>
                <p>Loading project...</p>
            </div>
        );
    }

    if (!project) {
        return (
            <div className="profile-error-message">
                <span className="material-icons-sharp">error</span>
                <p>Project not found</p>
                <button onClick={() => navigate('/projects')} className="close-error">
                    <span className="material-icons-sharp">arrow_back</span>
                    Back to Projects
                </button>
            </div>
        );
    }

    const completedStages = getCompletedStages();
    const totalStages = stages.length;
    const progressPercent = getProgressPercent();

    return (
        <div className="project-page-container">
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

            <div className="project-page-header">
                <button className="back-btn" onClick={() => navigate('/projects')}>
                    <span className="material-icons-sharp">arrow_back</span>
                </button>
                <div className="project-page-header-info">
                    {isEditingName ? (
                        <div className="project-name-edit">
                            <input
                                type="text"
                                value={projectName}
                                onChange={(e) => setProjectName(e.target.value)}
                                className="form-input"
                                autoFocus
                                onKeyDown={(e) => {
                                    if (e.key === 'Enter') handleSaveName();
                                    if (e.key === 'Escape') setIsEditingName(false);
                                }}
                            />
                            <button className="icon-btn approve" onClick={handleSaveName}>
                                <span className="material-icons-sharp">check</span>
                            </button>
                            <button className="icon-btn reject" onClick={() => setIsEditingName(false)}>
                                <span className="material-icons-sharp">close</span>
                            </button>
                        </div>
                    ) : (
                        <>
                            <h2>{project.name}</h2>
                            <button className="project-rename-btn" onClick={handleStartEditName} title="Rename project">
                                <span className="material-icons-sharp">edit</span>
                            </button>
                        </>
                    )}
                    <span className={`status-badge ${project.status === 'active' ? 'active' : 'inactive'}`}>
                        {project.status}
                    </span>
                </div>
            </div>

            <div className="project-nav">
                <button 
                    className={`project-nav-btn ${activeTab === 'overview' ? 'active' : ''}`}
                    onClick={() => setActiveTab('overview')}
                >
                    <span className="material-icons-sharp">dashboard</span>
                    Overview
                </button>
                <button 
                    className={`project-nav-btn ${activeTab === 'team' ? 'active' : ''}`}
                    onClick={() => setActiveTab('team')}
                >
                    <span className="material-icons-sharp">group</span>
                    Team & Supervisor
                </button>
                <button 
                    className={`project-nav-btn ${activeTab === 'stages' ? 'active' : ''}`}
                    onClick={() => setActiveTab('stages')}
                >
                    <span className="material-icons-sharp">assignment</span>
                    Stages
                </button>
            </div>

            {activeTab === 'overview' && (
                <div className="project-overview">
                    <div className="project-description-section">
                        {isEditingDescription ? (
                            <div className="description-edit">
                                <textarea
                                    value={projectDescription}
                                    onChange={(e) => setProjectDescription(e.target.value)}
                                    className="form-textarea"
                                    rows="4"
                                    placeholder="Project description..."
                                    autoFocus
                                />
                                <div className="description-edit-actions">
                                    <button className="profile-save-btn" onClick={handleSaveDescription}>
                                        <span className="material-icons-sharp">check</span> Save
                                    </button>
                                    <button className="profile-cancel-btn" onClick={() => setIsEditingDescription(false)}>
                                        <span className="material-icons-sharp">close</span> Cancel
                                    </button>
                                </div>
                            </div>
                        ) : (
                            <div className="description-display">
                                <h3>Description</h3>
                                {project.description ? (
                                    <p>{project.description}</p>
                                ) : (
                                    <p className="text-muted">No description</p>
                                )}
                                <button className="project-rename-btn" onClick={handleStartEditDescription} title="Edit description">
                                    <span className="material-icons-sharp">edit</span>
                                </button>
                            </div>
                        )}
                    </div>

                    <div className="project-progress-section">
                        <h3>Progress</h3>
                        <div className="project-progress-stats">
                            <span className="progress-text">
                                {completedStages} / {totalStages} stages completed
                            </span>
                            <span className="progress-percent">{progressPercent}%</span>
                        </div>
                        <div className="project-progress-bar">
                            <div 
                                className="project-progress-fill"
                                style={{ width: `${progressPercent}%` }}
                            ></div>
                        </div>
                    </div>

                    <div className="project-stages-overview">
                        <h3>Stages</h3>
                        {stages.length > 0 ? (
                            <div className="stages-grid">
                                {stages.map((stage, index) => (
                                    <div key={stage.id} className={`stage-card ${getStageStatusClass(stage.status)}`}>
                                        <div className="stage-card-icon">
                                            <span className="material-icons-sharp">
                                                {getStageStatusIcon(stage.status)}
                                            </span>
                                        </div>
                                        <div className="stage-card-content">
                                            <span className="stage-card-number">Stage {index + 1}</span>
                                            <span className="stage-card-name">{stage.name}</span>
                                            <span className="stage-card-status">{stage.status.replace('_', ' ')}</span>
                                        </div>
                                    </div>
                                ))}
                            </div>
                        ) : (
                            <div className="stages-empty">
                                <span className="material-icons-sharp">flag</span>
                                <p>No stages yet</p>
                            </div>
                        )}
                    </div>
                </div>
            )}

            {activeTab === 'team' && (
                <div className="project-team-tab">
                    <div className="project-team-section">
                        <div className="team-header">
                            <h3>Team ({teamMembers.length})</h3>
                        </div>

                        <div className="add-member-form" ref={searchRef}>
                            <div className="email-search-container">
                                <div className="email-search-input-wrapper">
                                    <span className="material-icons-sharp">search</span>
                                    <input
                                        type="text"
                                        placeholder="Search by name or email..."
                                        value={newMemberQuery}
                                        onChange={(e) => handleSearchUsers(e.target.value)}
                                        className="form-input search-input"
                                        onFocus={() => {
                                            if (searchResults.length > 0) {
                                                setShowDropdown(true);
                                            }
                                        }}
                                    />
                                    {searchLoading && <span className="search-spinner"></span>}
                                </div>
                                {showDropdown && searchResults.length > 0 && (
                                    <div className="search-results-dropdown">
                                        {searchResults.map(user => (
                                            <div 
                                                key={user.id} 
                                                className="search-result-item"
                                                onClick={() => handleSelectUser(user)}
                                            >
                                                <div className="search-result-avatar">
                                                    {user.photo_url ? (
                                                        <img src={user.photo_url} alt="" />
                                                    ) : (
                                                        <span className="material-icons-sharp">person</span>
                                                    )}
                                                </div>
                                                <div className="search-result-info">
                                                    <span className="search-result-name">
                                                        {formatUserName(user)}
                                                    </span>
                                                    <span className="search-result-email">{user.email}</span>
                                                </div>
                                                <span className="search-result-role-badge">{user.role}</span>
                                                <div className="search-result-add-icon">
                                                    <span className="material-icons-sharp">add</span>
                                                </div>
                                            </div>
                                        ))}
                                    </div>
                                )}
                                {showDropdown && searchResults.length === 0 && newMemberQuery.length >= 2 && !searchLoading && (
                                    <div className="search-results-dropdown">
                                        <div className="search-no-results">
                                            <span className="material-icons-sharp">person_off</span>
                                            <p>No users found</p>
                                        </div>
                                    </div>
                                )}
                            </div>
                            <button 
                                className="profile-save-btn" 
                                onClick={() => handleAddMember()}
                                disabled={addingMember || !newMemberQuery.trim()}
                            >
                                {addingMember ? 'Adding...' : 'Add'}
                            </button>
                        </div>

                        {teamMembers.length > 0 ? (
                            <div className="team-list">
                                {teamMembers.map(member => (
                                    <div key={member.user_id} className={`team-member-card ${member.role === 'leader' ? 'is-leader' : ''}`}>
                                        <div className={`team-member-avatar ${member.role === 'leader' ? 'leader' : ''}`}>
                                            <span className="material-icons-sharp">
                                                {member.role === 'leader' ? 'star' : 'person'}
                                            </span>
                                        </div>
                                        <div className="team-member-info">
                                            <span className="team-member-name">
                                                {formatUserName(member)}
                                                {member.role === 'leader' && (
                                                    <span className="leader-badge">Leader</span>
                                                )}
                                            </span>
                                            <span className="team-member-email">{member.email}</span>
                                        </div>
                                        <span className={`team-member-role-badge ${member.role}`}>
                                            {member.role}
                                        </span>
                                        {member.role !== 'leader' && (
                                            <button 
                                                className="team-member-remove"
                                                onClick={() => handleRemoveMember(member.email)}
                                                title="Remove member"
                                            >
                                                <span className="material-icons-sharp">close</span>
                                            </button>
                                        )}
                                    </div>
                                ))}
                            </div>
                        ) : (
                            <div className="team-empty">
                                <span className="material-icons-sharp">group</span>
                                <p>No team members yet</p>
                            </div>
                        )}
                    </div>

                    <div className="project-supervisor-section">
                        <h3>Supervisor</h3>
                        {supervisor ? (
                            <div className="supervisor-card">
                                <div className="supervisor-avatar">
                                    <span className="material-icons-sharp">school</span>
                                </div>
                                <div className="supervisor-info">
                                    <span className="supervisor-name">
                                        {supervisor.name || supervisor.email?.split('@')[0] || 'Supervisor'}
                                    </span>
                                    <span className="supervisor-email">{supervisor.email}</span>
                                    <span className="supervisor-role">Supervisor</span>
                                </div>
                            </div>
                        ) : (
                            <div className="team-empty">
                                <span className="material-icons-sharp">person_off</span>
                                <p>No supervisor assigned</p>
                            </div>
                        )}
                    </div>
                </div>
            )}

            {activeTab === 'stages' && (
                <div className="project-stages-tab">
                    <div className="project-stage-content">
                        <div className="stages-tab-header">
                            <h3>Stages</h3>
                            <button 
                                className="profile-edit-btn"
                                onClick={() => navigate(`/projects/${projectId}/stages`)}
                            >
                                <span className="material-icons-sharp">open_in_new</span>
                                Open Stage Form
                            </button>
                        </div>
                        
                        {stages.length > 0 ? (
                            <div className="stages-list-full">
                                {stages.map((stage, index) => (
                                    <div key={stage.id} className={`stage-detail-card ${getStageStatusClass(stage.status)}`}>
                                        <div className="stage-detail-header">
                                            <div className="stage-detail-icon">
                                                <span className="material-icons-sharp">
                                                    {getStageStatusIcon(stage.status)}
                                                </span>
                                            </div>
                                            <div className="stage-detail-info">
                                                <span className="stage-detail-number">Stage {index + 1}</span>
                                                <span className="stage-detail-name">{stage.name}</span>
                                            </div>
                                            <span className={`stage-detail-status ${getStageStatusClass(stage.status)}`}>
                                                {stage.status.replace('_', ' ')}
                                            </span>
                                        </div>
                                    </div>
                                ))}
                            </div>
                        ) : (
                            <div className="stages-empty">
                                <span className="material-icons-sharp">flag</span>
                                <p>No stages yet</p>
                            </div>
                        )}
                    </div>
                </div>
            )}
        </div>
    );
};

export default Project;