import React from 'react';
import { useParams } from 'react-router-dom';
import EntityList from './EntityList';

const EventsList = () => {
  const { status } = useParams();
  const filter = status || null;
  
  const getTitle = () => {
    const titles = {
      upcoming: 'Предстоящие события',
      completed: 'Завершенные события',
      cancelled: 'Отмененные события',
      draft: 'Черновики событий'
    };
    return titles[filter] || 'Все события';
  };

  return (
    <EntityList 
      type="events" 
      title={getTitle()}
      filter={filter}
      filterParam="status"
    />
  );
};

export default EventsList;