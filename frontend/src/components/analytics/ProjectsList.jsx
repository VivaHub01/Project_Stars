import React from 'react';
import { useParams } from 'react-router-dom';
import EntityList from './EntityList';

const ProjectsList = () => {
  const { status } = useParams();
  const filter = status || null;
  
  const getTitle = () => {
    const titles = {
      active: 'Активные проекты',
      completed: 'Завершенные проекты',
      archived: 'Архивные проекты',
      pending: 'Ожидающие проекты'
    };
    return titles[filter] || 'Все проекты';
  };

  return (
    <EntityList 
      type="projects" 
      title={getTitle()}
      filter={filter}
      filterParam="status"
    />
  );
};

export default ProjectsList;