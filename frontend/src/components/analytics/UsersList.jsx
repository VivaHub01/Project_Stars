import React from 'react';
import { useParams } from 'react-router-dom';
import EntityList from './EntityList';

const UsersList = () => {
  const { role } = useParams();
  const filter = role || null;
  
  const getTitle = () => {
    const titles = {
      superadmin: 'Суперадминистраторы',
      admin: 'Администраторы',
      supervisor: 'Супервайзеры',
      user: 'Обычные пользователи'
    };
    return titles[filter] || 'Все пользователи';
  };

  return (
    <EntityList 
      type="users" 
      title={getTitle()}
      filter={filter}
      filterParam="role"
    />
  );
};

export default UsersList;