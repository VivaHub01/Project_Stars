import { useState, useEffect } from 'react';
import usersAPI from '../api/users';

const useRoleCheck = () => {
  const [isAdmin, setIsAdmin] = useState(false);
  const [isSuperVisor, setIsSuperVisor] = useState(false);
  const [isUser, setIsUser] = useState(false);
  const [isSuperAdmin, setIsSuperAdmin] = useState(false);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const checkRole = async () => {
      try {
        const profile = await usersAPI.getCurrentUser();
        console.log("Profile data:", profile);
        
        setIsSuperAdmin(profile.role === 'superadmin');
        setIsAdmin(profile.role === 'admin');
        setIsSuperVisor(profile.role === 'supervisor');
        setIsUser(profile.role === 'user');
        
        setIsLoading(false);
      } catch (err) {
        console.error('Error checking role:', err);
        setError(err);
        setIsLoading(false);
      }
    };
    
    checkRole();
  }, []);

  return {
    isSuperAdmin,
    isAdmin,
    isSuperVisor,
    isUser,
    isLoading,
    error
  };
};

export default useRoleCheck;