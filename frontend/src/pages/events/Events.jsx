// frontend/src/pages/events/Events.jsx
import React, { useState, useEffect, useCallback } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import EventCalendar from '../../components/events/EventCalendar';
import eventsAPI from '../../api/events';
import universitiesAPI from '../../api/universities';
import universityStudentsAPI from '../../api/universityStudents';
import useRoleCheck from '../../hooks/useRoleCheck';
import '../../styles/pages/events/events.css';

const Events = () => {
  const { slug } = useParams();
  const navigate = useNavigate();
  const [events, setEvents] = useState([]);
  const [university, setUniversity] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [success, setSuccess] = useState(null);
  const [viewMode, setViewMode] = useState('list');
  
  // Состояния для формы
  const [isCreating, setIsCreating] = useState(false);
  const [editingEventId, setEditingEventId] = useState(null);
  const [eventForm, setEventForm] = useState({
    title: '',
    description: '',
    location: '',
    start_date: '',
    end_date: '',
    max_participants: '',
    recurrence: 'none',
    recurrence_days: [],
    recurrence_end_date: '',
    color: '#7380ec',
    is_active: true,
    status: 'published',
    visibility: 'public'
  });
  const [recurrenceDays, setRecurrenceDays] = useState([]);
  const [imageFile, setImageFile] = useState(null);
  const [imagePreview, setImagePreview] = useState(null);
  
  // Состояния для участников
  const [selectedEvent, setSelectedEvent] = useState(null);
  const [participants, setParticipants] = useState([]);
  const [showParticipants, setShowParticipants] = useState(false);
  
  // Состояния для календаря
  const [selectedDay, setSelectedDay] = useState(null);
  const [dayEvents, setDayEvents] = useState([]);
  
  // Состояния для пользователя
  const [currentUser, setCurrentUser] = useState(null);
  const [studentStatus, setStudentStatus] = useState(null);
  const [registering, setRegistering] = useState(false);

  const { isSuperVisor, isAdmin, isSuperAdmin, isLoading: roleLoading } = useRoleCheck();
  const canManageEvents = isSuperVisor || isAdmin || isSuperAdmin;

  // Дни недели для повторения
  const weekDays = [
    { value: 0, label: 'Воскресенье' },
    { value: 1, label: 'Понедельник' },
    { value: 2, label: 'Вторник' },
    { value: 3, label: 'Среда' },
    { value: 4, label: 'Четверг' },
    { value: 5, label: 'Пятница' },
    { value: 6, label: 'Суббота' }
  ];

  // Функция проверки доступа к событию
  const canViewEvent = useCallback((event) => {
    // Если событие публичное - всегда показываем
    if (event.visibility === 'public' || !event.visibility) {
      return true;
    }
    // Если событие университетское - проверяем привязку
    if (event.visibility === 'university') {
      // Если нет статуса студента - скрываем (кроме админов)
      if (!studentStatus) {
        return canManageEvents;
      }
      // Проверяем привязку к университету
      return studentStatus.is_attached && 
             studentStatus.university_slug === event.university_slug;
    }
    return false;
  }, [studentStatus, canManageEvents]);

  // Загрузка данных
  useEffect(() => {
    fetchCurrentUser();
    fetchStudentStatus();
    
    if (slug) {
      fetchUniversity();
      fetchEvents();
    } else {
      fetchAllEvents();
    }
  }, [slug]);

  useEffect(() => {
    if (selectedDay) {
      const dateStr = selectedDay.toISOString().split('T')[0];
      console.log('📅 Выбранный день:', dateStr);
      
      const eventsForDay = events.filter(event => {
        const start = new Date(event.start_date);
        const end = new Date(event.end_date);
        
        // ВАЖНО: используем UTC методы для сравнения
        const startDay = new Date(Date.UTC(
          start.getUTCFullYear(),
          start.getUTCMonth(),
          start.getUTCDate()
        ));
        const endDay = new Date(Date.UTC(
          end.getUTCFullYear(),
          end.getUTCMonth(),
          end.getUTCDate()
        ));
        const selectedDayDate = new Date(Date.UTC(
          selectedDay.getFullYear(),
          selectedDay.getMonth(),
          selectedDay.getDate()
        ));
        
        const isInRange = selectedDayDate >= startDay && selectedDayDate <= endDay;
        const canView = canViewEvent(event);
        
        console.log(`📌 Событие ${event.title}:`, {
          start: event.start_date,
          end: event.end_date,
          startDay: startDay.toISOString().split('T')[0],
          endDay: endDay.toISOString().split('T')[0],
          selectedDay: dateStr,
          isInRange,
          canView
        });
        
        return isInRange && canView;
      });
      
      console.log('📋 События для дня:', eventsForDay);
      setDayEvents(eventsForDay);
    } else {
      setDayEvents([]);
    }
  }, [selectedDay, events, canViewEvent]);

  // Функции загрузки данных
  const fetchCurrentUser = async () => {
    try {
      const { default: usersAPI } = await import('../../api/users');
      const user = await usersAPI.getCurrentUser();
      setCurrentUser(user);
    } catch (err) {
      console.error('Error getting current user:', err);
    }
  };

  const fetchStudentStatus = async () => {
    try {
      const data = await universityStudentsAPI.getUserStatus();
      setStudentStatus(data || { is_attached: false, status: null });
    } catch (err) {
      console.error('Error fetching student status:', err);
      setStudentStatus({ is_attached: false, status: null });
    }
  };

  const fetchUniversity = async () => {
    try {
      const data = await universitiesAPI.getUniversity(slug);
      setUniversity(data);
    } catch (err) {
      console.error('Error fetching university:', err);
    }
  };

  const fetchEvents = async () => {
    try {
      setLoading(true);
      const data = await eventsAPI.getUniversityEvents(slug);
      setEvents(data);
      setError(null);
    } catch (err) {
      console.error('Error fetching events:', err);
      setError('Failed to load events');
    } finally {
      setLoading(false);
    }
  };

  const fetchAllEvents = async () => {
    try {
      setLoading(true);
      const data = await eventsAPI.getAllEvents();
      setEvents(data);
      setError(null);
    } catch (err) {
      console.error('Error fetching events:', err);
      setError('Failed to load events');
    } finally {
      setLoading(false);
    }
  };

  // Получение метки повторения
  const getRecurrenceLabel = (recurrence) => {
    const labels = {
      none: 'Не повторяется',
      daily: 'Ежедневно',
      weekly: 'Еженедельно',
      biweekly: 'Раз в две недели',
      monthly: 'Ежемесячно'
    };
    return labels[recurrence] || recurrence;
  };

  // Форматирование даты
  const formatDate = (dateString) => {
    const date = new Date(dateString);
    return date.toLocaleDateString('ru-RU', {
      day: 'numeric',
      month: 'long',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  // Получение статуса события
  const getStatusBadge = (event) => {
    if (event.status === 'cancelled') {
      return <span className="event-status-badge cancelled">Отменено</span>;
    }
    if (event.status === 'completed') {
      return <span className="event-status-badge completed">Завершено</span>;
    }
    if (event.status === 'draft') {
      return <span className="event-status-badge draft">Черновик</span>;
    }
    if (isEventFull(event)) {
      return <span className="event-status-badge full">Мест нет</span>;
    }
    return <span className="event-status-badge active">Активно</span>;
  };

  const isEventFull = (event) => {
    return event.max_participants && event.current_participants >= event.max_participants;
  };

  const isUserRegistered = (event) => {
    return event.participants?.some(p => p.id === currentUser?.id);
  };

  // Обработчики формы
  const handleCreateClick = () => {
    setIsCreating(true);
    setEditingEventId(null);
    resetForm();
  };

  const handleEditClick = (event) => {
    setEditingEventId(event.id);
    setIsCreating(false);
    setEventForm({
      title: event.title,
      description: event.description || '',
      location: event.location,
      start_date: event.start_date.slice(0, 16),
      end_date: event.end_date.slice(0, 16),
      max_participants: event.max_participants || '',
      recurrence: event.recurrence || 'none',
      recurrence_days: event.recurrence_days || [],
      recurrence_end_date: event.recurrence_end_date || '',
      color: event.color || '#7380ec',
      is_active: event.is_active,
      status: event.status,
      visibility: event.visibility || 'public'
    });
    setRecurrenceDays(event.recurrence_days || []);
    setImagePreview(eventsAPI.getEventImageUrl(event.id));
    setImageFile(null);
  };

  const handleCancelEdit = () => {
    setEditingEventId(null);
    setIsCreating(false);
    resetForm();
  };

  const resetForm = () => {
    setEventForm({
      title: '',
      description: '',
      location: '',
      start_date: '',
      end_date: '',
      max_participants: '',
      recurrence: 'none',
      recurrence_days: [],
      recurrence_end_date: '',
      color: '#7380ec',
      is_active: true,
      status: 'published',
      visibility: 'public'
    });
    setRecurrenceDays([]);
    setImageFile(null);
    setImagePreview(null);
  };

  const handleInputChange = (e) => {
    const { name, value, type, checked } = e.target;
    setEventForm(prev => ({ 
      ...prev, 
      [name]: type === 'checkbox' ? checked : value 
    }));
  };

  const handleDayToggle = (day) => {
    setRecurrenceDays(prev => {
      if (prev.includes(day)) {
        return prev.filter(d => d !== day);
      } else {
        return [...prev, day];
      }
    });
  };

  const handleImageSelect = (e) => {
    const file = e.target.files[0];
    if (file) {
      setImageFile(file);
      const reader = new FileReader();
      reader.onloadend = () => {
        setImagePreview(reader.result);
      };
      reader.readAsDataURL(file);
    }
  };

  const handleCreateEvent = async () => {
    try {
      if (!validateForm()) return;

      const eventData = prepareEventData();
      let createdEvent;
      if (slug) {
        createdEvent = await eventsAPI.createEvent(slug, eventData);
      } else {
        createdEvent = await eventsAPI.createEvent(eventData);
      }

      if (imageFile) {
        await eventsAPI.uploadEventImage(createdEvent.id, imageFile);
      }

      setSuccess('Событие успешно создано!');
      setTimeout(() => setSuccess(null), 3000);
      await fetchEvents();
      setIsCreating(false);
      setError(null);
    } catch (err) {
      setError(err.response?.data?.detail || 'Ошибка при создании события');
    }
  };

  const handleUpdateEvent = async () => {
    try {
      if (!validateForm()) return;

      const eventData = prepareEventData();
      await eventsAPI.updateEvent(editingEventId, eventData);

      if (imageFile) {
        await eventsAPI.uploadEventImage(editingEventId, imageFile);
      }

      setSuccess('Событие успешно обновлено!');
      setTimeout(() => setSuccess(null), 3000);
      await fetchEvents();
      setEditingEventId(null);
      setError(null);
    } catch (err) {
      setError(err.response?.data?.detail || 'Ошибка при обновлении события');
    }
  };

  const validateForm = () => {
    if (!eventForm.title.trim()) {
      setError('Название события обязательно');
      return false;
    }
    if (!eventForm.location.trim()) {
      setError('Место проведения обязательно');
      return false;
    }
    if (!eventForm.start_date || !eventForm.end_date) {
      setError('Дата начала и окончания обязательны');
      return false;
    }

    const startDate = new Date(eventForm.start_date);
    const endDate = new Date(eventForm.end_date);
    if (startDate >= endDate) {
      setError('Дата окончания должна быть позже даты начала');
      return false;
    }
    return true;
  };

  const prepareEventData = () => {
    return {
      ...eventForm,
      recurrence_days: recurrenceDays.length > 0 ? recurrenceDays : null,
      max_participants: eventForm.max_participants ? parseInt(eventForm.max_participants) : null,
      recurrence_end_date: eventForm.recurrence_end_date || null
    };
  };

// В Events.jsx, замените функцию handleDeleteEvent на:

  const handleDeleteEvent = async (eventId) => {
    if (!window.confirm('Вы уверены, что хотите удалить это событие?')) return;

    try {
      await eventsAPI.deleteEvent(eventId);
      setSuccess('Событие успешно удалено!');
      setTimeout(() => setSuccess(null), 3000);
      await fetchEvents(); // Перезагружаем список событий
    } catch (err) {
      if (err.response?.status === 404) {
        // Событие уже удалено, просто обновляем список
        setSuccess('Событие уже было удалено');
        setTimeout(() => setSuccess(null), 2000);
        await fetchEvents();
      } else {
        setError('Ошибка при удалении события: ' + (err.response?.data?.detail || err.message));
      }
    }
  };

  const handleRegisterForEvent = async (eventId) => {
    try {
      setRegistering(true);
      await eventsAPI.registerForEvent(eventId);
      setSuccess('Вы успешно зарегистрировались на событие!');
      setTimeout(() => setSuccess(null), 3000);
      await fetchEvents();
    } catch (err) {
      setError(err.response?.data?.detail || 'Ошибка при регистрации');
    } finally {
      setRegistering(false);
    }
  };

  const handleUnregisterFromEvent = async (eventId) => {
    try {
      setRegistering(true);
      await eventsAPI.unregisterFromEvent(eventId);
      setSuccess('Вы успешно отменили регистрацию!');
      setTimeout(() => setSuccess(null), 3000);
      await fetchEvents();
    } catch (err) {
      setError(err.response?.data?.detail || 'Ошибка при отмене регистрации');
    } finally {
      setRegistering(false);
    }
  };

  const handleViewParticipants = async (event) => {
    try {
      const data = await eventsAPI.getEventParticipants(event.id);
      setParticipants(data);
      setSelectedEvent(event);
      setShowParticipants(true);
    } catch (err) {
      setError('Ошибка при загрузке участников');
    }
  };

  const handleCloseParticipants = () => {
    setShowParticipants(false);
    setSelectedEvent(null);
    setParticipants([]);
  };

  // Обработчики для календаря
  const handleCalendarDayClick = (date) => {
    setSelectedDay(date);
  };

  const handleCalendarEventClick = (event) => {
    // Показываем детали события или переходим на страницу события
    console.log('Event clicked:', event);
    // Можно открыть модалку или перейти на страницу события
  };

  if (loading || roleLoading) {
    return (
      <div className="profile-loading">
        <div className="loading-spinner"></div>
        <p>Загрузка событий...</p>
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

      {error && (
        <div className="profile-error-message">
          <span className="material-icons-sharp">error</span>
          <p>{error}</p>
          <button onClick={() => setError(null)} className="close-error">
            <span className="material-icons-sharp">close</span>
          </button>
        </div>
      )}

      <div className="events-container">
        <div className="events-header">
          <div>
            <h2>События</h2>
            <p className="events-subtitle">{university?.name || 'Все университеты'}</p>
          </div>
          <div className="events-header-actions">
            <div className="events-view-toggle">
              <button 
                className={`view-toggle-btn ${viewMode === 'list' ? 'active' : ''}`}
                onClick={() => setViewMode('list')}
              >
                <span className="material-icons-sharp">list</span>
              </button>
              <button 
                className={`view-toggle-btn ${viewMode === 'calendar' ? 'active' : ''}`}
                onClick={() => setViewMode('calendar')}
              >
                <span className="material-icons-sharp">calendar_today</span>
              </button>
            </div>
            {canManageEvents && (
              <button className="profile-edit-btn" onClick={handleCreateClick}>
                <span className="material-icons-sharp">add</span>
                Создать событие
              </button>
            )}
          </div>
        </div>

        {/* Форма создания/редактирования */}
        {(isCreating || editingEventId) && (
          <div className="event-form-container">
            <div className="event-form-header">
              <h3>{isCreating ? 'Создать событие' : 'Редактировать событие'}</h3>
              <button className="close-form-btn" onClick={handleCancelEdit}>
                <span className="material-icons-sharp">close</span>
              </button>
            </div>
            <div className="event-form">
              <div className="form-row">
                <div className="form-group">
                  <label>Название *</label>
                  <input
                    type="text"
                    name="title"
                    value={eventForm.title}
                    onChange={handleInputChange}
                    className="form-input"
                    placeholder="Название события"
                  />
                </div>
                <div className="form-group">
                  <label>Место проведения *</label>
                  <input
                    type="text"
                    name="location"
                    value={eventForm.location}
                    onChange={handleInputChange}
                    className="form-input"
                    placeholder="Место проведения"
                  />
                </div>
              </div>

              <div className="form-group">
                <label>Описание</label>
                <textarea
                  name="description"
                  value={eventForm.description}
                  onChange={handleInputChange}
                  className="form-textarea"
                  rows="3"
                  placeholder="Описание события"
                />
              </div>

              <div className="form-row">
                <div className="form-group">
                  <label>Дата начала *</label>
                  <input
                    type="datetime-local"
                    name="start_date"
                    value={eventForm.start_date}
                    onChange={handleInputChange}
                    className="form-input"
                  />
                </div>
                <div className="form-group">
                  <label>Дата окончания *</label>
                  <input
                    type="datetime-local"
                    name="end_date"
                    value={eventForm.end_date}
                    onChange={handleInputChange}
                    className="form-input"
                  />
                </div>
              </div>

              <div className="form-row">
                <div className="form-group">
                  <label>Максимальное количество участников</label>
                  <input
                    type="number"
                    name="max_participants"
                    value={eventForm.max_participants}
                    onChange={handleInputChange}
                    className="form-input"
                    placeholder="0 - без ограничений"
                  />
                </div>
                <div className="form-group">
                  <label>Цвет события</label>
                  <input
                    type="color"
                    name="color"
                    value={eventForm.color}
                    onChange={handleInputChange}
                    className="form-input-color"
                  />
                </div>
              </div>

              <div className="form-group">
                <label>Видимость</label>
                <select
                  name="visibility"
                  value={eventForm.visibility}
                  onChange={handleInputChange}
                  className="form-input"
                >
                  <option value="public">Публичное</option>
                  <option value="university">Только для университета</option>
                </select>
              </div>

              <div className="form-group">
                <label>Повторение</label>
                <select
                  name="recurrence"
                  value={eventForm.recurrence}
                  onChange={handleInputChange}
                  className="form-input"
                >
                  <option value="none">Не повторяется</option>
                  <option value="daily">Ежедневно</option>
                  <option value="weekly">Еженедельно</option>
                  <option value="biweekly">Раз в две недели</option>
                  <option value="monthly">Ежемесячно</option>
                </select>
              </div>

              {eventForm.recurrence !== 'none' && (
                <>
                  <div className="form-group">
                    <label>Дни недели</label>
                    <div className="days-checkbox-group">
                      {weekDays.map(day => (
                        <label key={day.value} className="day-checkbox">
                          <input
                            type="checkbox"
                            checked={recurrenceDays.includes(day.value)}
                            onChange={() => handleDayToggle(day.value)}
                          />
                          <span>{day.label}</span>
                        </label>
                      ))}
                    </div>
                  </div>
                  <div className="form-group">
                    <label>Дата окончания повторения</label>
                    <input
                      type="date"
                      name="recurrence_end_date"
                      value={eventForm.recurrence_end_date}
                      onChange={handleInputChange}
                      className="form-input"
                    />
                  </div>
                </>
              )}

              <div className="form-row">
                <div className="form-group">
                  <label>Изображение</label>
                  <input
                    type="file"
                    accept="image/*"
                    onChange={handleImageSelect}
                    className="form-input-file"
                  />
                  {imagePreview && (
                    <div className="event-image-preview">
                      <img src={imagePreview} alt="Превью" />
                    </div>
                  )}
                </div>
                <div className="form-group">
                  <label>Статус</label>
                  <select
                    name="status"
                    value={eventForm.status}
                    onChange={handleInputChange}
                    className="form-input"
                  >
                    <option value="draft">Черновик</option>
                    <option value="published">Опубликовано</option>
                  </select>
                </div>
              </div>

              <div className="form-group">
                <label>
                  <input
                    type="checkbox"
                    name="is_active"
                    checked={eventForm.is_active}
                    onChange={handleInputChange}
                  />
                  <span>Активно</span>
                </label>
              </div>

              <div className="form-actions">
                <button className="profile-cancel-btn" onClick={handleCancelEdit}>
                  Отмена
                </button>
                <button 
                  className="profile-save-btn" 
                  onClick={isCreating ? handleCreateEvent : handleUpdateEvent}
                >
                  {isCreating ? 'Создать' : 'Сохранить'}
                </button>
              </div>
            </div>
          </div>
        )}

        {/* Список событий */}
        {viewMode === 'list' && (
          <div className="events-list">
            {events.length === 0 ? (
              <div className="events-empty">
                <span className="material-icons-sharp">event</span>
                <p>Нет событий</p>
              </div>
            ) : (
              events.filter(canViewEvent).map(event => (
                <div key={event.id} className="event-card" style={{ borderLeftColor: event.color || '#7380ec' }}>
                  <div className="event-card-header">
                    <div className="event-card-info">
                      <h3>{event.title}</h3>
                      <div className="event-card-meta">
                        <span className="event-meta-item">
                          <span className="material-icons-sharp">location_on</span>
                          {event.location}
                        </span>
                        <span className="event-meta-item">
                          <span className="material-icons-sharp">schedule</span>
                          {formatDate(event.start_date)}
                        </span>
                        {event.recurrence !== 'none' && (
                          <span className="event-meta-item">
                            <span className="material-icons-sharp">repeat</span>
                            {getRecurrenceLabel(event.recurrence)}
                          </span>
                        )}
                      </div>
                      {event.description && (
                        <p className="event-description">{event.description}</p>
                      )}
                    </div>
                    <div className="event-card-actions">
                      {getStatusBadge(event)}
                      <span className="event-participants-count">
                        <span className="material-icons-sharp">people</span>
                        {event.current_participants}
                        {event.max_participants && `/${event.max_participants}`}
                      </span>
                    </div>
                  </div>
                  <div className="event-card-actions-bottom">
                    {canManageEvents && (
                      <>
                        <button 
                          className="event-action-btn edit"
                          onClick={() => handleEditClick(event)}
                        >
                          <span className="material-icons-sharp">edit</span>
                        </button>
                        <button 
                          className="event-action-btn delete"
                          onClick={() => handleDeleteEvent(event.id)}
                        >
                          <span className="material-icons-sharp">delete</span>
                        </button>
                      </>
                    )}
                    {event.status === 'published' && event.is_active && !isEventFull(event) && canViewEvent(event) && (
                      <button 
                        className="event-action-btn register"
                        onClick={() => handleRegisterForEvent(event.id)}
                        disabled={registering}
                      >
                        <span className="material-icons-sharp">event</span>
                        {isUserRegistered(event) ? 'Зарегистрирован' : 'Записаться'}
                      </button>
                    )}
                    <button 
                      className="event-action-btn participants"
                      onClick={() => handleViewParticipants(event)}
                    >
                      <span className="material-icons-sharp">group</span>
                      Участники
                    </button>
                  </div>
                </div>
              ))
            )}
          </div>
        )}

        {/* Календарь */}
        {viewMode === 'calendar' && (
          <div className="calendar-section">
            <EventCalendar 
              events={events.filter(canViewEvent)}
              onEventClick={handleCalendarEventClick}
              onDayClick={handleCalendarDayClick}
            />
            
            {/* Список событий выбранного дня */}
            {selectedDay && (
              <div className="day-events-section">
                <div className="day-events-header">
                  <h3>События {selectedDay.toLocaleDateString('ru-RU', { day: 'numeric', month: 'long', year: 'numeric' })}</h3>
                  <button className="day-events-close" onClick={() => setSelectedDay(null)}>
                    <span className="material-icons-sharp">close</span>
                  </button>
                </div>
                
                {dayEvents.length === 0 ? (
                  <div className="day-events-empty">
                    <span className="material-icons-sharp">event</span>
                    <p>Нет событий в этот день</p>
                  </div>
                ) : (
                  <div className="day-events-list">
                    {dayEvents.map(event => (
                      <div key={event.id} className="event-card day-event-card" style={{ borderLeftColor: event.color || '#7380ec' }}>
                        <div className="event-card-header">
                          <div className="event-card-info">
                            <h3>{event.title}</h3>
                            <div className="event-card-meta">
                              <span className="event-meta-item">
                                <span className="material-icons-sharp">location_on</span>
                                {event.location}
                              </span>
                              <span className="event-meta-item">
                                <span className="material-icons-sharp">schedule</span>
                                {formatDate(event.start_date)}
                              </span>
                              {event.recurrence !== 'none' && (
                                <span className="event-meta-item">
                                  <span className="material-icons-sharp">repeat</span>
                                  {getRecurrenceLabel(event.recurrence)}
                                </span>
                              )}
                            </div>
                            {event.description && (
                              <p className="event-description">{event.description}</p>
                            )}
                          </div>
                          <div className="event-card-actions">
                            {getStatusBadge(event)}
                            <span className="event-participants-count">
                              <span className="material-icons-sharp">people</span>
                              {event.current_participants}
                              {event.max_participants && `/${event.max_participants}`}
                            </span>
                          </div>
                        </div>
                        <div className="event-card-actions-bottom">
                          {canManageEvents && (
                            <>
                              <button 
                                className="event-action-btn edit"
                                onClick={() => handleEditClick(event)}
                              >
                                <span className="material-icons-sharp">edit</span>
                              </button>
                              <button 
                                className="event-action-btn delete"
                                onClick={() => handleDeleteEvent(event.id)}
                              >
                                <span className="material-icons-sharp">delete</span>
                              </button>
                            </>
                          )}
                          {event.status === 'published' && event.is_active && !isEventFull(event) && canViewEvent(event) && (
                            <button 
                              className="event-action-btn register"
                              onClick={() => handleRegisterForEvent(event.id)}
                              disabled={registering}
                            >
                              <span className="material-icons-sharp">event</span>
                              {isUserRegistered(event) ? 'Зарегистрирован' : 'Записаться'}
                            </button>
                          )}
                          <button 
                            className="event-action-btn participants"
                            onClick={() => handleViewParticipants(event)}
                          >
                            <span className="material-icons-sharp">group</span>
                            Участники
                          </button>
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            )}
          </div>
        )}
      </div>

      {/* Модальное окно участников */}
      {showParticipants && selectedEvent && (
        <div className="modal-overlay" onClick={handleCloseParticipants}>
          <div className="modal-content participants-modal" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <h3>Участники: {selectedEvent.title}</h3>
              <button className="modal-close" onClick={handleCloseParticipants}>
                <span className="material-icons-sharp">close</span>
              </button>
            </div>
            <div className="modal-body">
              {participants.length === 0 ? (
                <p className="text-muted">Нет зарегистрированных участников</p>
              ) : (
                <div className="participants-list">
                  {participants.map(p => (
                    <div key={p.user_id} className="participant-item">
                      <div className="participant-avatar">
                        <span className="material-icons-sharp">person</span>
                      </div>
                      <div className="participant-info">
                        <span className="participant-name">{p.name || p.email}</span>
                        <span className="participant-email">{p.email}</span>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        </div>
      )}
    </>
  );
};

export default Events;