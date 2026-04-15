import { useState } from 'react';
import { Outlet } from 'react-router-dom';
import Navbar from './Navbar';
import Header from './Header';
import Sidebar from './Sidebar';

const Layout = () => (
  <div className="#">
      <Navbar/>
      <Outlet/>
  </div>
);

const AuthLayout = () => {
  const [isSidebarVisible, setIsSidebarVisible] = useState(false);

  const toggleSidebar = () => {
    setIsSidebarVisible(!isSidebarVisible);
  };

  return (
    <div className='container'>
      <Sidebar 
        isSidebarVisible={isSidebarVisible} 
        toggleSidebar={toggleSidebar} 
      />
      <main>
        <Header toggleSidebar={toggleSidebar}/>
        <Outlet/>
      </main>
    </div>
  );
};

export { Layout, AuthLayout };