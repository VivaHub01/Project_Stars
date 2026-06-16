import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import analyticsAPI from '../../api/analytics';
import '../../styles/components/analytics/EntityList.css';

const EntityList = ({ type, title, filter, filterParam }) => {
  const navigate = useNavigate();
  const [data, setData] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchData();
  }, [type, filter]);

  const fetchData = async () => {
    try {
      setLoading(true);
      setError(null);
      let response = [];

      switch (type) {
        case 'projects':
          response = await analyticsAPI.getProjectsList(filter);
          break;
        case 'events':
          response = await analyticsAPI.getEventsList(filter);
          break;
        case 'universities':
          response = await analyticsAPI.getUniversitiesList(filter);
          break;
        case 'users':
          response = await analyticsAPI.getUsersList(filter);
          break;
        default:
          setError('Неизвестный тип');
          return;
      }

      setData(response || []);
    } catch (err) {
      console.error(`Error fetching ${type}:`, err);
      setError(`Не удалось загрузить ${title.toLowerCase()}`);
    } finally {
      setLoading(false);
    }
  };

  const handleItemClick = (item) => {
    switch (type) {
      case 'projects':
        navigate(`/projects/${item.id}`);
        break;
      case 'universities':
        navigate(`/university/${item.slug}`);
        break;
      case 'events':
        navigate(`/events/${item.id}`);
        break;
      case 'users':
        navigate(`/profile/${item.id}`);
        break;
      default:
        break;
    }
  };

  const getItemIcon = (item) => {
    switch (type) {
      case 'projects':
        return 'rocket_launch';
      case 'events':
        return 'event';
      case 'universities':
        return 'school';
      case 'users':
        return 'person';
      default:
        return 'list';
    }
  };

  const getItemTitle = (item) => {
    switch (type) {
      case 'projects':
        return item.name;
      case 'events':
        return item.title;
      case 'universities':
        return item.name;
      case 'users':
        return item.name || item.email;
      default:
        return 'Без названия';
    }
  };

  const getItemSubtitle = (item) => {
    switch (type) {
      case 'projects':
        return item.description || 'Нет описания';
      case 'events':
        return `${item.location} • ${new Date(item.start_date).toLocaleDateString('ru-RU')}`;
      case 'universities':
        return `${item.city}, ${item.region}`;
      case 'users':
        return item.email;
      default:
        return '';
    }
  };

  const getItemStatus = (item) => {
    switch (type) {
      case 'projects':
        return item.status;
      case 'events':
        return item.status;
      case 'universities':
        return item.is_active ? 'active' : 'inactive';
      case 'users':
        return item.role;
      default:
        return '';
    }
  };

  const getStatusLabel = (status) => {
    const labels = {
      active: 'Активен',
      completed: 'Завершен',
      archived: 'Архивный',
      pending: 'Ожидает',
      published: 'Опубликовано',
      draft: 'Черновик',
      cancelled: 'Отменен',
      true: 'Активен',
      false: 'Неактивен'
    };
    return labels[status] || status;
  };

  const getStatusClass = (status) => {
    const classes = {
      active: 'active',
      completed: 'completed',
      archived: 'archived',
      pending: 'pending',
      published: 'published',
      draft: 'draft',
      cancelled: 'cancelled',
      true: 'active',
      false: 'inactive'
    };
    return classes[status] || '';
  };

  if (loading) {
    return (
      <div className="entity-loading">
        <div className="loading-spinner"></div>
        <p>Загрузка {title.toLowerCase()}...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="entity-error">
        <span className="material-icons-sharp">error</span>
        <p>{error}</p>
        <button onClick={fetchData} className="retry-btn">
          <span className="material-icons-sharp">refresh</span>
          Повторить
        </button>
      </div>
    );
  }

  if (data.length === 0) {
    return (
      <div className="entity-empty">
        <span className="material-icons-sharp">inbox</span>
        <p>Нет {title.toLowerCase()} для отображения</p>
      </div>
    );
  }

  return (
    <div className="entity-list-container">
      <div className="entity-list-header">
        <h2>{title}</h2>
        <span className="entity-count">{data.length} записей</span>
      </div>
      <div className="entity-list">
        {data.map((item, index) => (
          <div 
            key={item.id || index} 
            className="entity-item"
            onClick={() => handleItemClick(item)}
          >
            <div className="entity-item-icon">
              <span className="material-icons-sharp">{getItemIcon(item)}</span>
            </div>
            <div className="entity-item-content">
              <div className="entity-item-title">{getItemTitle(item)}</div>
              <div className="entity-item-subtitle">{getItemSubtitle(item)}</div>
            </div>
            <div className={`entity-item-status ${getStatusClass(getItemStatus(item))}`}>
              {getStatusLabel(getItemStatus(item))}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export default EntityList;