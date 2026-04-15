import { useState, useEffect } from 'react';

const useTheme = () => {
  const [isDarkTheme, setIsDarkTheme] = useState(() => {
    const savedTheme = localStorage.getItem('theme');
    return savedTheme ? savedTheme === 'dark' : false;
  });

  useEffect(() => {
    if (isDarkTheme) {
      document.body.classList.add('dark-theme-variables');
      localStorage.setItem('theme', 'dark');
    } else {
      document.body.classList.remove('dark-theme-variables');
      localStorage.setItem('theme', 'light');
    }
  }, [isDarkTheme]);

  const toggleTheme = () => {
    setIsDarkTheme(!isDarkTheme);
  };

  return { isDarkTheme, toggleTheme };
};

export default useTheme;