import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import analyticsAPI from '../../api/analytics';
import useRoleCheck from '../../hooks/useRoleCheck';
import '../../styles/pages/analytics/analytics.css';

const Analytics = () => {
  const navigate = useNavigate();
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [overview, setOverview] = useState(null);
  const [projectStats, setProjectStats] = useState(null);
  const [eventStats, setEventStats] = useState(null);
  const [universityStats, setUniversityStats] = useState(null);
  const [userStats, setUserStats] = useState(null);
  const [activityData, setActivityData] = useState(null);
  const [period, setPeriod] = useState('month');
  const [selectedTab, setSelectedTab] = useState('overview');

  const { isAdmin, isSuperAdmin, isLoading: roleLoading } = useRoleCheck();
  const canViewAnalytics = isAdmin || isSuperAdmin;

  useEffect(() => {
    if (!roleLoading && !canViewAnalytics) {
      navigate('/profile');
      return;
    }
  }, [roleLoading, canViewAnalytics, navigate]);

  useEffect(() => {
    if (canViewAnalytics) {
      fetchAllData();
    }
  }, [canViewAnalytics, period]);

  const fetchAllData = async () => {
    try {
      setLoading(true);
      setError(null);

      const [
        overviewData,
        projectData,
        eventData,
        universityData,
        userData,
        activityData
      ] = await Promise.all([
        analyticsAPI.getOverview(),
        analyticsAPI.getProjectStats(),
        analyticsAPI.getEventStats(),
        analyticsAPI.getUniversityStats(),
        analyticsAPI.getUserStats(),
        analyticsAPI.getActivityChart(period)
      ]);

      setOverview(overviewData);
      setProjectStats(projectData);
      setEventStats(eventData);
      setUniversityStats(universityData);
      setUserStats(userData);
      setActivityData(activityData);
    } catch (err) {
      console.error('Error fetching analytics:', err);
      setError('Не удалось загрузить статистику');
    } finally {
      setLoading(false);
    }
  };

  const handleCardClick = (type, filter = null) => {
    // Навигация на страницу списка
    switch (type) {
      case 'projects':
        navigate(filter ? `/analytics/projects/${filter}` : '/analytics/projects');
        break;
      case 'events':
        navigate(filter ? `/analytics/events/${filter}` : '/analytics/events');
        break;
      case 'universities':
        navigate(filter ? `/analytics/universities/${filter}` : '/analytics/universities');
        break;
      case 'users':
        navigate(filter ? `/analytics/users/${filter}` : '/analytics/users');
        break;
      default:
        break;
    }
  };

  const handlePeriodChange = (e) => {
    setPeriod(e.target.value);
  };

  const getStatusColor = (status) => {
    const colors = {
      active: 'var(--color-success)',
      completed: 'var(--color-primary)',
      archived: 'var(--color-info-dark)',
      pending: 'var(--color-warning)',
      cancelled: 'var(--color-danger)'
    };
    return colors[status] || 'var(--color-dark-variant)';
  };

  const getStatusLabel = (status) => {
    const labels = {
      active: 'Активные',
      completed: 'Завершенные',
      archived: 'Архивные',
      pending: 'Ожидающие',
      cancelled: 'Отмененные'
    };
    return labels[status] || status;
  };

  // Компонент для карточки статистики
  const StatCard = ({ title, value, icon, color = 'var(--color-primary)', subtitle = null, onClick }) => (
    <div className="stat-card" onClick={onClick} style={{ cursor: 'pointer' }}>
      <div className="stat-card-header">
        <div className="stat-icon" style={{ backgroundColor: color + '20', color: color }}>
          <span className="material-icons-sharp">{icon}</span>
        </div>
        <div className="stat-info">
          <h3>{value}</h3>
          <p>{title}</p>
          {subtitle && <small>{subtitle}</small>}
        </div>
      </div>
    </div>
  );

  // Компонент для графика активности
  const ActivityChart = ({ data }) => {
    if (!data || data.length === 0) {
      return (
        <div className="chart-empty">
          <span className="material-icons-sharp">data_usage</span>
          <p>Нет данных для отображения</p>
        </div>
      );
    }

    // Находим максимальное значение для масштабирования
    const maxValue = Math.max(
      ...data.map(d => Math.max(d.projects_created, d.events_created, d.users_registered, 1))
    );

    return (
      <div className="chart-container">
        <div className="chart-legend">
          <div className="legend-item">
            <span className="legend-color" style={{ backgroundColor: 'var(--color-primary)' }}></span>
            <span>Проекты</span>
          </div>
          <div className="legend-item">
            <span className="legend-color" style={{ backgroundColor: 'var(--color-success)' }}></span>
            <span>События</span>
          </div>
          <div className="legend-item">
            <span className="legend-color" style={{ backgroundColor: 'var(--color-warning)' }}></span>
            <span>Пользователи</span>
          </div>
        </div>
        <div className="chart-bars">
          {data.map((item, index) => (
            <div key={index} className="chart-bar-group">
              <div className="chart-bar-wrapper">
                <div 
                  className="chart-bar projects"
                  style={{ height: `${(item.projects_created / maxValue) * 100}%` }}
                  title={`Проекты: ${item.projects_created}`}
                ></div>
                <div 
                  className="chart-bar events"
                  style={{ height: `${(item.events_created / maxValue) * 100}%` }}
                  title={`События: ${item.events_created}`}
                ></div>
                <div 
                  className="chart-bar users"
                  style={{ height: `${(item.users_registered / maxValue) * 100}%` }}
                  title={`Пользователи: ${item.users_registered}`}
                ></div>
              </div>
              <div className="chart-label">{item.date.slice(5)}</div>
            </div>
          ))}
        </div>
      </div>
    );
  };

  // Рендер содержимого вкладок
  const renderTabContent = () => {
    switch (selectedTab) {
      case 'overview':
        return (
          <div className="overview-stats">
            <StatCard 
              title="Всего проектов" 
              value={overview?.total_projects || 0} 
              icon="rocket_launch" 
              color="var(--color-primary)"
              onClick={() => handleCardClick('projects')}
            />
            <StatCard 
              title="Всего событий" 
              value={overview?.total_events || 0} 
              icon="event" 
              color="var(--color-success)"
              onClick={() => handleCardClick('events')}
            />
            <StatCard 
              title="Всего университетов" 
              value={overview?.total_universities || 0} 
              icon="school" 
              color="var(--color-warning)"
              onClick={() => handleCardClick('universities')}
            />
            <StatCard 
              title="Всего пользователей" 
              value={overview?.total_users || 0} 
              icon="person" 
              color="var(--color-info-dark)"
              onClick={() => handleCardClick('users')}
            />
            <StatCard 
              title="Супервайзеров" 
              value={overview?.total_supervisors || 0} 
              icon="visibility" 
              color="var(--color-primary-variant)"
              onClick={() => handleCardClick('users', 'supervisor')}
            />
            <StatCard 
              title="Администраторов" 
              value={overview?.total_admins || 0} 
              icon="admin_panel_settings" 
              color="var(--color-danger)"
              onClick={() => handleCardClick('users', 'admin')}
            />
          </div>
        );

      case 'projects':
        return (
          <div className="stats-section">
            <div className="stats-grid">
              <StatCard 
                title="Всего проектов" 
                value={projectStats?.total || 0} 
                icon="rocket_launch" 
                color="var(--color-primary)"
                onClick={() => handleCardClick('projects')}
              />
              <StatCard 
                title="Активные" 
                value={projectStats?.active || 0} 
                icon="play_circle" 
                color="var(--color-success)"
                onClick={() => handleCardClick('projects', 'active')}
              />
              <StatCard 
                title="Завершенные" 
                value={projectStats?.completed || 0} 
                icon="check_circle" 
                color="var(--color-primary)"
                onClick={() => handleCardClick('projects', 'completed')}
              />
              <StatCard 
                title="Участников" 
                value={projectStats?.total_members || 0} 
                icon="group" 
                color="var(--color-info-dark)"
              />
            </div>
            
            <div className="status-bars-section">
              <h4>Статусы проектов</h4>
              <div className="status-bars">
                {projectStats?.by_status && Object.entries(projectStats.by_status).map(([status, count]) => (
                  <div key={status} className="status-bar-item">
                    <div className="status-bar-label">
                      <span>{getStatusLabel(status)}</span>
                      <span>{count}</span>
                    </div>
                    <div className="status-bar-track">
                      <div 
                        className="status-bar-fill"
                        style={{ 
                          width: `${(count / (projectStats.total || 1)) * 100}%`,
                          backgroundColor: getStatusColor(status)
                        }}
                      ></div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        );

      case 'events':
        return (
          <div className="stats-section">
            <div className="stats-grid">
              <StatCard 
                title="Всего событий" 
                value={eventStats?.total || 0} 
                icon="event" 
                color="var(--color-primary)"
                onClick={() => handleCardClick('events')}
              />
              <StatCard 
                title="Предстоящие" 
                value={eventStats?.upcoming || 0} 
                icon="today" 
                color="var(--color-success)"
                onClick={() => handleCardClick('events', 'upcoming')}
              />
              <StatCard 
                title="Завершенные" 
                value={eventStats?.completed || 0} 
                icon="event_available" 
                color="var(--color-info-dark)"
                onClick={() => handleCardClick('events', 'completed')}
              />
              <StatCard 
                title="Участников" 
                value={eventStats?.total_participants || 0} 
                icon="people" 
                color="var(--color-warning)"
              />
            </div>
          </div>
        );

      case 'universities':
        return (
          <div className="stats-section">
            <div className="stats-grid">
              <StatCard 
                title="Всего университетов" 
                value={universityStats?.total || 0} 
                icon="school" 
                color="var(--color-primary)"
                onClick={() => handleCardClick('universities')}
              />
              <StatCard 
                title="Активные" 
                value={universityStats?.active || 0} 
                icon="check_circle" 
                color="var(--color-success)"
                onClick={() => handleCardClick('universities', 'active')}
              />
              <StatCard 
                title="Неактивные" 
                value={universityStats?.inactive || 0} 
                icon="cancel" 
                color="var(--color-danger)"
                onClick={() => handleCardClick('universities', 'inactive')}
              />
              <StatCard 
                title="Супервайзеров" 
                value={universityStats?.total_supervisors || 0} 
                icon="visibility" 
                color="var(--color-info-dark)"
              />
            </div>
          </div>
        );

      case 'users':
        return (
          <div className="stats-section">
            <div className="stats-grid">
              <StatCard 
                title="Всего пользователей" 
                value={userStats?.total || 0} 
                icon="person" 
                color="var(--color-primary)"
                onClick={() => handleCardClick('users')}
              />
              <StatCard 
                title="Супервайзеры" 
                value={userStats?.supervisors || 0} 
                icon="visibility" 
                color="var(--color-success)"
                onClick={() => handleCardClick('users', 'supervisor')}
              />
              <StatCard 
                title="Администраторы" 
                value={userStats?.admins + userStats?.superadmins || 0} 
                icon="admin_panel_settings" 
                color="var(--color-warning)"
                onClick={() => handleCardClick('users', 'admin')}
              />
              <StatCard 
                title="Обычные пользователи" 
                value={userStats?.users || 0} 
                icon="person_outline" 
                color="var(--color-info-dark)"
                onClick={() => handleCardClick('users', 'user')}
              />
            </div>
          </div>
        );

      default:
        return null;
    }
  };

  if (loading || roleLoading) {
    return (
      <div className="profile-loading">
        <div className="loading-spinner"></div>
        <p>Загрузка аналитики...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="profile-error-message">
        <span className="material-icons-sharp">error</span>
        <p>{error}</p>
        <button onClick={() => fetchAllData()} className="retry-btn">
          <span className="material-icons-sharp">refresh</span>
          Повторить
        </button>
      </div>
    );
  }

  return (
    <div className="analytics-container">
      <div className="analytics-header">
        <h2>Аналитика</h2>
        <p className="analytics-subtitle">Статистика и метрики платформы</p>
      </div>

      {/* Вкладки */}
      <div className="analytics-tabs">
        <button 
          className={`analytics-tab ${selectedTab === 'overview' ? 'active' : ''}`}
          onClick={() => setSelectedTab('overview')}
        >
          <span className="material-icons-sharp">dashboard</span>
          Обзор
        </button>
        <button 
          className={`analytics-tab ${selectedTab === 'projects' ? 'active' : ''}`}
          onClick={() => setSelectedTab('projects')}
        >
          <span className="material-icons-sharp">rocket_launch</span>
          Проекты
        </button>
        <button 
          className={`analytics-tab ${selectedTab === 'events' ? 'active' : ''}`}
          onClick={() => setSelectedTab('events')}
        >
          <span className="material-icons-sharp">event</span>
          События
        </button>
        <button 
          className={`analytics-tab ${selectedTab === 'universities' ? 'active' : ''}`}
          onClick={() => setSelectedTab('universities')}
        >
          <span className="material-icons-sharp">school</span>
          Университеты
        </button>
        <button 
          className={`analytics-tab ${selectedTab === 'users' ? 'active' : ''}`}
          onClick={() => setSelectedTab('users')}
        >
          <span className="material-icons-sharp">person</span>
          Пользователи
        </button>
      </div>

      {/* Содержимое выбранной вкладки */}
      <div className="analytics-content">
        {renderTabContent()}
      </div>

      {/* График активности */}
      <div className="activity-section">
        <div className="chart-card">
          <div className="chart-card-header">
            <h3>Активность</h3>
            <select value={period} onChange={handlePeriodChange} className="chart-period-select">
              <option value="week">За неделю</option>
              <option value="month">За месяц</option>
              <option value="year">За год</option>
            </select>
          </div>
          <ActivityChart data={activityData?.data || []} />
        </div>
      </div>
    </div>
  );
};

export default Analytics;