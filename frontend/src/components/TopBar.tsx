import React from 'react';
import { useAuth } from '../context/AuthContext';
import { useNavigate } from 'react-router-dom';

const TopBar = () => {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  return (
    <header className="fixed top-0 right-0 w-full md:w-[calc(100%-280px)] h-16 bg-background/60 backdrop-blur-md border-b border-white/5 flex justify-between items-center px-6 z-40">
      <div className="flex items-center gap-4 md:hidden">
        <span className="material-symbols-outlined text-primary text-2xl">menu</span>
      </div>
      
      <div className="hidden md:flex font-display-lg text-display-lg font-black text-primary text-3xl font-bold tracking-tight">
        HireMe Dashboard
      </div>
      
      <div className="flex items-center gap-4">
        <span className="material-symbols-outlined text-on-surface-variant hover:text-primary transition-all cursor-pointer text-xl">notifications</span>
        <span className="material-symbols-outlined text-on-surface-variant hover:text-primary transition-all cursor-pointer text-xl">security</span>
        <span className="material-symbols-outlined text-on-surface-variant hover:text-primary transition-all cursor-pointer text-xl mr-2">settings</span>
        
        <div className="hidden md:flex flex-col items-end border-l border-white/10 pl-6 mr-2">
          <span className="text-on-surface font-bold text-sm">Vivek</span>
          <span className="text-on-surface-variant text-[11px] font-mono tracking-wider">satyam@gmail.com</span>
        </div>
        
        <button 
          onClick={handleLogout}
          className="flex items-center gap-1 text-on-surface-variant hover:text-primary transition-all cursor-pointer text-sm font-medium ml-2"
          title="Logout"
        >
          <span className="material-symbols-outlined text-[18px]">logout</span>
          Logout
        </button>
      </div>
    </header>
  );
};

export default TopBar;
