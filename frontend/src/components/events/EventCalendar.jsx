// frontend/src/components/events/EventCalendar.jsx
import React, { useState, useEffect } from 'react';
import '../../styles/components/events/EventCalendar.css';

const EventCalendar = ({ events, onEventClick, onDayClick }) => {
  const [calendarDate, setCalendarDate] = useState(new Date());
  const [calendarEvents, setCalendarEvents] = useState({});
  const [selectedDay, setSelectedDay] = useState(null);

  const monthNames = [
    'Январь', 'Февраль', 'Март', 'Апрель', 'Май', 'Июнь',
    'Июль', 'Август', 'Сентябрь', 'Октябрь', 'Ноябрь', 'Декабрь'
  ];

  const dayNames = ['Вс', 'Пн', 'Вт', 'Ср', 'Чт', 'Пт', 'Сб'];

  // Группировка событий по дням - ИСПРАВЛЕНО
  useEffect(() => {
    if (events.length === 0) {
      setCalendarEvents({});
      return;
    }

    const grouped = {};
    events.forEach(event => {
      const start = new Date(event.start_date);
      const end = new Date(event.end_date);
      
      // ИСПРАВЛЕНО: используем UTC методы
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
      
      // Проходим по дням от startDay до endDay
      for (let d = new Date(startDay); d <= endDay; d.setUTCDate(d.getUTCDate() + 1)) {
        const key = d.toISOString().split('T')[0];
        if (!grouped[key]) {
          grouped[key] = [];
        }
        grouped[key].push(event);
      }
    });

    setCalendarEvents(grouped);
  }, [events]);

  // Календарные функции
  const getDaysInMonth = (year, month) => {
    return new Date(Date.UTC(year, month + 1, 0)).getUTCDate();
  };

  const getFirstDayOfMonth = (year, month) => {
    return new Date(Date.UTC(year, month, 1)).getUTCDay();
  };

  const handlePrevMonth = () => {
    setCalendarDate(new Date(calendarDate.getFullYear(), calendarDate.getMonth() - 1, 1));
    setSelectedDay(null);
  };

  const handleNextMonth = () => {
    setCalendarDate(new Date(calendarDate.getFullYear(), calendarDate.getMonth() + 1, 1));
    setSelectedDay(null);
  };

  const handleToday = () => {
    setCalendarDate(new Date());
    setSelectedDay(null);
  };

  const handleDayClick = (day) => {
    if (day === null) return;
    const selectedDate = new Date(Date.UTC(calendarDate.getFullYear(), calendarDate.getMonth(), day));
    setSelectedDay(selectedDate);
    if (onDayClick) {
      onDayClick(selectedDate);
    }
  };

  const handleEventClick = (event) => {
    if (onEventClick) {
      onEventClick(event);
    }
  };

  // Рендер календаря
  const renderCalendar = () => {
    const year = calendarDate.getFullYear();
    const month = calendarDate.getMonth();
    const daysInMonth = getDaysInMonth(year, month);
    const firstDay = getFirstDayOfMonth(year, month);
    
    const days = [];
    for (let i = 0; i < firstDay; i++) {
      days.push(null);
    }
    for (let i = 1; i <= daysInMonth; i++) {
      days.push(i);
    }

    const today = new Date();
    const isToday = (day) => {
      return today.getFullYear() === year && 
             today.getMonth() === month && 
             today.getDate() === day;
    };

    const isSelected = (day) => {
      if (!selectedDay) return false;
      return selectedDay.getFullYear() === year && 
             selectedDay.getMonth() === month && 
             selectedDay.getDate() === day;
    };

    return (
      <div className="calendar-container">
        <div className="calendar-header">
          <button className="calendar-nav-btn" onClick={handlePrevMonth}>
            <span className="material-icons-sharp">chevron_left</span>
          </button>
          <h3>{monthNames[month]} {year}</h3>
          <button className="calendar-nav-btn" onClick={handleNextMonth}>
            <span className="material-icons-sharp">chevron_right</span>
          </button>
          <button className="calendar-today-btn" onClick={handleToday}>
            Сегодня
          </button>
        </div>
        
        <div className="calendar-grid">
          {dayNames.map(day => (
            <div key={day} className="calendar-weekday">
              {day}
            </div>
          ))}
          
          {days.map((day, index) => {
            if (day === null) {
              return <div key={`empty-${index}`} className="calendar-day empty"></div>;
            }
            
            const dateStr = `${year}-${String(month + 1).padStart(2, '0')}-${String(day).padStart(2, '0')}`;
            const dayEvents = calendarEvents[dateStr] || [];
            
            return (
              <div 
                key={`day-${day}`} 
                className={`calendar-day ${isToday(day) ? 'today' : ''} ${isSelected(day) ? 'selected' : ''}`}
                onClick={() => handleDayClick(day)}
              >
                <span className="calendar-day-number">{day}</span>
                <div className="calendar-events">
                  {dayEvents.slice(0, 3).map(event => (
                    <div 
                      key={event.id} 
                      className="calendar-event-item"
                      style={{ backgroundColor: event.color || '#7380ec' }}
                      onClick={(e) => {
                        e.stopPropagation();
                        handleEventClick(event);
                      }}
                    >
                      <span className="calendar-event-title">{event.title}</span>
                    </div>
                  ))}
                  {dayEvents.length > 3 && (
                    <div className="calendar-event-more">
                      +{dayEvents.length - 3}
                    </div>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      </div>
    );
  };

  return renderCalendar();
};

export default EventCalendar;