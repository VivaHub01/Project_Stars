import React from 'react';
import { useParams } from 'react-router-dom';
import EntityList from './EntityList';

const UniversitiesList = () => {
  const { status } = useParams();
  const isActive = status === 'active' ? true : status === 'inactive' ? false : null;
  
  const getTitle = () => {
    const titles = {
      active: 'Активные университеты',
      inactive: 'Неактивные университеты'
    };
    return titles[status] || 'Все университеты';
  };

  return (
    <EntityList 
      type="universities" 
      title={getTitle()}
      filter={isActive}
      filterParam="is_active"
    />
  );
};

export default UniversitiesList;