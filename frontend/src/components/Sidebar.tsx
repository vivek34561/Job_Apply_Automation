import React from 'react';
import { NavLink } from 'react-router-dom';

interface SidebarProps {
  isSidebarOpen?: boolean;
  setIsSidebarOpen?: (val: boolean) => void;
}

const Sidebar: React.FC<SidebarProps> = ({ isSidebarOpen = true, setIsSidebarOpen }) => {
  const navItems = [
    { name: 'Automation', path: '/automation', icon: 'precision_manufacturing' },
    { name: 'Analytics', path: '/analytics', icon: 'analytics' },
    { name: 'History', path: '/history', icon: 'history' },
    { name: 'AI Tailor', path: '/tailor', icon: 'auto_awesome' },
  ];
  
  const settingsItem = { name: 'Settings', path: '/settings', icon: 'settings' };

  return (
    <nav className={`hidden md:flex ${isSidebarOpen ? 'w-[280px] px-4' : 'w-[80px] px-2 items-center'} h-screen fixed left-0 top-0 bg-surface-container bg-surface-container-low backdrop-blur-xl border-r border-white/10 shadow-2xl flex-col py-6 z-50 transition-all duration-300`}>
      
      {/* Logo Area */}
      <div className={`flex ${isSidebarOpen ? 'flex-row items-center justify-between mb-10 px-2' : 'flex-col items-center mb-8 gap-6'} w-full`}>
        {isSidebarOpen ? (
          <div>
            <h1 className="font-display-lg font-bold text-primary text-2xl tracking-tight">HireMe AI</h1>
            <p className="font-label-sm text-xs text-on-surface-variant mt-0.5">Pro Account</p>
          </div>
        ) : (
          <div className="flex items-center justify-center">
            {/* Sparkle Logo */}
            <svg width="32" height="32" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
              <defs>
                <linearGradient id="sparkleGrad" x1="0%" y1="0%" x2="100%" y2="100%">
                  <stop offset="0%" stopColor="#4edea3" />
                  <stop offset="50%" stopColor="#3b82f6" />
                  <stop offset="100%" stopColor="#ef4444" />
                </linearGradient>
              </defs>
              <path d="M12 2L14.8 9.2L22 12L14.8 14.8L12 22L9.2 14.8L2 12L9.2 9.2L12 2Z" fill="url(#sparkleGrad)" />
            </svg>
          </div>
        )}
        
        {/* Toggle Button */}
        <button 
          onClick={() => setIsSidebarOpen && setIsSidebarOpen(!isSidebarOpen)}
          className={`text-on-surface-variant hover:text-white transition-colors flex items-center justify-center shrink-0`}
        >
          <span className="material-symbols-outlined text-[32px]">
            {isSidebarOpen ? 'toggle_on' : 'toggle_off'}
          </span>
        </button>
      </div>
      
      {/* New Run Button */}
      {isSidebarOpen ? (
        <button className="w-full bg-primary text-on-primary py-2 rounded-lg font-label-md text-label-md mb-10 shadow-[0_0_15px_rgba(173,198,255,0.3)] hover:opacity-90 transition-opacity flex items-center justify-center gap-2">
          <span className="material-symbols-outlined text-[18px]">add</span>
          New Run
        </button>
      ) : (
        <button className="w-12 h-12 bg-primary text-on-primary rounded-full mb-10 shadow-[0_0_15px_rgba(173,198,255,0.3)] hover:opacity-90 transition-opacity flex items-center justify-center shrink-0">
          <span className="material-symbols-outlined text-[24px]">edit_square</span>
        </button>
      )}

      {/* Nav Links */}
      <div className={`flex flex-col gap-2 flex-grow ${isSidebarOpen ? '' : 'items-center w-full'}`}>
        {navItems.map((item) => (
          <NavLink
            key={item.path}
            to={item.path}
            title={!isSidebarOpen ? item.name : undefined}
            className={({ isActive }) =>
              `flex items-center transition-colors ${isSidebarOpen ? 'gap-3 px-4 py-2 rounded-lg w-full' : 'justify-center w-12 h-12 rounded-full mb-2'} ${
                isActive
                  ? isSidebarOpen 
                    ? 'text-primary font-bold border-r-2 border-primary bg-white/5' 
                    : 'text-primary bg-white/10'
                  : 'text-on-surface-variant hover:bg-white/5 hover:text-white'
              }`
            }
          >
            {({ isActive }) => (
              <>
                <span 
                  className={`material-symbols-outlined ${!isSidebarOpen ? 'text-[24px]' : ''}`}
                  style={{ fontVariationSettings: isActive ? "'FILL' 1" : "'FILL' 0" }}
                >
                  {item.icon}
                </span>
                {isSidebarOpen && <span className="font-label-md text-label-md">{item.name}</span>}
              </>
            )}
          </NavLink>
        ))}
      </div>

      {/* Settings */}
      <div className={`mt-auto ${isSidebarOpen ? '' : 'w-full flex justify-center'}`}>
        <NavLink
            to={settingsItem.path}
            title={!isSidebarOpen ? settingsItem.name : undefined}
            className={({ isActive }) =>
              `flex items-center transition-colors ${isSidebarOpen ? 'gap-3 px-4 py-2 rounded-lg w-full' : 'justify-center w-12 h-12 rounded-full relative'} ${
                isActive
                  ? isSidebarOpen 
                    ? 'text-primary font-bold border-r-2 border-primary bg-white/5' 
                    : 'text-primary'
                  : 'text-on-surface-variant hover:bg-white/5 hover:text-white'
              }`
            }
          >
            {({ isActive }) => (
              <>
                <span 
                  className={`material-symbols-outlined ${!isSidebarOpen ? 'text-[24px]' : ''}`}
                  style={{ fontVariationSettings: isActive ? "'FILL' 1" : "'FILL' 0" }}
                >
                  {settingsItem.icon}
                </span>
                {!isSidebarOpen && isActive && (
                  <span className="absolute top-0 right-0 w-3 h-3 bg-primary rounded-full border-2 border-surface-container-low"></span>
                )}
                {isSidebarOpen && <span className="font-label-md text-label-md">{settingsItem.name}</span>}
              </>
            )}
          </NavLink>
      </div>
    </nav>
  );
};

export default Sidebar;
