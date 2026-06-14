import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import projectsAPI from '../../api/projects';
import '../../styles/pages/projects/projects.css';

const Projects = () => {
    const navigate = useNavigate();
    const [projects, setProjects] = useState([]);
    const [searchTerm, setSearchTerm] = useState('');
    const [isLoading, setIsLoading] = useState(true);
    const [error, setError] = useState(null);
    const [success, setSuccess] = useState(null);
    const [statusFilter, setStatusFilter] = useState('all');

    useEffect(() => {
        fetchProjects();
    }, []);

    const fetchProjects = async () => {
        try {
            setIsLoading(true);
            const data = await projectsAPI.getAllProjects();
            console.log('Projects data:', data);
            setProjects(data);
        } catch (err) {
            console.error('Error fetching projects:', err);
            setError('Failed to load projects');
        } finally {
            setIsLoading(false);
        }
    };

    const filteredProjects = projects.filter(project => {
        const matchesSearch = project.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
            project.description?.toLowerCase().includes(searchTerm.toLowerCase());
        const matchesStatus = statusFilter === 'all' || project.status === statusFilter;
        return matchesSearch && matchesStatus;
    });

    const handleProjectClick = (project) => {
        navigate(`/projects/${project.id}`);
    };

    const getStatusClass = (status) => {
        const classes = {
            active: 'success',
            completed: 'info',
            archived: 'danger',
            pending: 'warning'
        };
        return classes[status] || 'default';
    };

    const getStatusIcon = (status) => {
        const icons = {
            active: 'play_circle',
            completed: 'check_circle',
            archived: 'archive',
            pending: 'hourglass_empty'
        };
        return icons[status] || 'help';
    };

    const getProgressPercent = (project) => {
        const total = project.total_stages || 0;
        const completed = project.completed_stages || 0;
        if (total === 0) return 0;
        return Math.round((completed / total) * 100);
    };

    const statusFilters = [
        { key: 'all', label: 'All Projects' },
        { key: 'active', label: 'Active' },
        { key: 'completed', label: 'Completed' },
        { key: 'archived', label: 'Archived' },
        { key: 'pending', label: 'Pending' }
    ];

    if (isLoading) {
        return (
            <div className="profile-loading">
                <div className="loading-spinner"></div>
                <p>Loading projects...</p>
            </div>
        );
    }

    return (
        <div className="projects-container">
            <div className="projects-header">
                <h2>Projects</h2>
                <div className="projects-search-box">
                    <span className="material-icons-sharp">search</span>
                    <input 
                        type="text" 
                        placeholder="Search projects..."
                        value={searchTerm}
                        onChange={(e) => setSearchTerm(e.target.value)}
                    />
                </div>
            </div>

            <div className="projects-filters">
                {statusFilters.map(filter => {
                    const count = filter.key === 'all' 
                        ? projects.length 
                        : projects.filter(p => p.status === filter.key).length;
                    
                    return (
                        <button
                            key={filter.key}
                            className={`projects-filter-btn ${statusFilter === filter.key ? 'active' : ''}`}
                            onClick={() => setStatusFilter(filter.key)}
                        >
                            {filter.label}
                            <span className="filter-count">{count}</span>
                        </button>
                    );
                })}
            </div>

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

            <div className="projects-cards">
                {filteredProjects.length === 0 ? (
                    <div className="projects-empty">
                        <span className="material-icons-sharp">rocket_launch</span>
                        <h3>No projects found</h3>
                        <p>You don't have any projects yet</p>
                    </div>
                ) : (
                    filteredProjects.map(project => {
                        const progressPercent = getProgressPercent(project);
                        const totalStages = project.total_stages || 0;
                        const completedStages = project.completed_stages || 0;
                        
                        return (
                            <div 
                                key={project.id} 
                                className="projects-card"
                                onClick={() => handleProjectClick(project)}
                            >
                                <div className="projects-card-header">
                                    <div className="projects-card-icon">
                                        <span className="material-icons-sharp">rocket_launch</span>
                                    </div>
                                    <button 
                                        className={`projects-status-badge ${getStatusClass(project.status)}`}
                                        onClick={(e) => e.stopPropagation()}
                                    >
                                        <span className="material-icons-sharp">{getStatusIcon(project.status)}</span>
                                        {project.status}
                                    </button>
                                </div>
                                
                                <div className="projects-card-content">
                                    <h3 className="projects-name">{project.name}</h3>
                                    
                                    {project.description && (
                                        <p className="projects-description">{project.description}</p>
                                    )}
                                    
                                    <div className="projects-meta">
                                        <div className="projects-meta-item">
                                            <span className="material-icons-sharp">group</span>
                                            <span>{project.team_size || 0} members</span>
                                        </div>
                                        <div className="projects-meta-item">
                                            <span className="material-icons-sharp">flag</span>
                                            <span>{completedStages}/{totalStages} stages</span>
                                        </div>
                                    </div>
                                    
                                    {totalStages > 0 && (
                                        <div className="projects-progress">
                                            <div className="projects-progress-bar">
                                                <div 
                                                    className={`projects-progress-fill ${getStatusClass(project.status)}`}
                                                    style={{ width: `${progressPercent}%` }}
                                                ></div>
                                            </div>
                                        </div>
                                    )}
                                </div>
                            </div>
                        );
                    })
                )}
            </div>
        </div>
    );
};

export default Projects;