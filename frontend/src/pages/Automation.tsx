import React, { useState, useEffect } from 'react';
import api from '../api/api';

const Automation = () => {
  const [isRunning, setIsRunning] = useState(false);
  const [logs, setLogs] = useState<string[]>([]);
  const [config, setConfig] = useState({
    persona: 'AI Engineer',
    location: 'Bengaluru, India',
    datePosted: 'r86400',
    experienceLevel: '2',
    distance: '25',
    easyApply: 'true',
    dailyCap: 45,
    batchSize: 15,
    time: '10:00',
    enabled: false
  });
  const [saveSuccess, setSaveSuccess] = useState(false);

  // Fetch status on mount and interval
  useEffect(() => {
    const fetchStatus = async () => {
      try {
        const res = await api.get('/status');
        setIsRunning(res.data.isRunning);
        setLogs(res.data.logs);
      } catch (e) {
        console.error(e);
      }
    };
    
    fetchStatus();
    const intervalId = setInterval(fetchStatus, 3000);
    
    // Fetch initial schedule config
    const fetchSchedule = async () => {
      try {
        const res = await api.get('/schedule');
        if (res.data) {
          setConfig(res.data);
        }
      } catch (e) {
        console.error(e);
      }
    };
    fetchSchedule();
    
    return () => clearInterval(intervalId);
  }, []);

  const handleSaveConfig = async () => {
    try {
      await api.post('/schedule', config);
      setSaveSuccess(true);
      setTimeout(() => setSaveSuccess(false), 3000);
    } catch (e) {
      console.error(e);
    }
  };

  const handleStart = async () => {
    try {
      await api.post('/start-campaign', config);
      setIsRunning(true);
    } catch (e) {
      console.error(e);
    }
  };

  const handleStop = async () => {
    try {
      await api.post('/stop-campaign');
      setIsRunning(false);
    } catch (e) {
      console.error(e);
    }
  };

  return (
    <>
      {/* Alert Banner Example */}
      {/* <div className="bg-error-container text-on-error-container p-4 rounded-lg border border-error/30 flex items-start gap-4 shadow-[0_0_20px_rgba(147,0,10,0.2)] animate-pulse">
        <span className="material-symbols-outlined text-error">warning</span>
        <div>
          <h3 className="font-label-md text-label-md font-bold text-error">Security Alert: CAPTCHA Detected</h3>
          <p className="font-body-md text-body-md text-sm opacity-90 mt-1">Execution paused. Manual intervention required to clear security check on target platform.</p>
        </div>
        <button className="ml-auto text-error hover:opacity-80 text-sm font-label-md px-3 py-1 bg-error/10 rounded">Resolve</button>
      </div> */}

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        
        {/* Control Hub (Left/Top) */}
        <div className="lg:col-span-8 flex flex-col gap-6">
          
          {/* Main Action Row */}
          <div className="glass-panel rounded-xl p-6 flex flex-wrap gap-4 justify-between items-center relative overflow-hidden">
            <div className="absolute -right-20 -top-20 w-64 h-64 bg-primary/10 rounded-full blur-3xl"></div>
            <div>
              <h2 className="font-headline-md text-headline-md text-on-surface">Campaign Execution</h2>
              <div className="flex items-center gap-2 mt-2">
                <span className={`w-2 h-2 rounded-full ${isRunning ? 'bg-secondary shadow-[0_0_8px_#4edea3] animate-pulse' : 'bg-outline'}`}></span>
                <span className={`font-label-sm text-label-sm ${isRunning ? 'text-secondary' : 'text-on-surface-variant'}`}>
                  Status: {isRunning ? 'Running' : 'Stopped'}
                </span>
              </div>
            </div>
            
            <div className="flex gap-3 z-10">
              <button 
                onClick={handleStop}
                disabled={!isRunning}
                className={`w-14 h-14 rounded-full border flex items-center justify-center transition-colors group ${
                  isRunning 
                  ? 'bg-error/20 border-error/30 hover:bg-error/30 text-error shadow-[0_0_15px_rgba(255,180,171,0.1)]' 
                  : 'bg-surface-container border-white/10 text-on-surface-variant opacity-50 cursor-not-allowed'
                }`}
              >
                <span className="material-symbols-outlined text-3xl">stop</span>
              </button>
              
              <button 
                onClick={handleStart}
                disabled={isRunning}
                className={`h-14 px-6 rounded-full font-label-md text-label-md font-bold flex items-center gap-2 transition-opacity shadow-[0_10px_20px_rgba(173,198,255,0.2)] ${
                  isRunning 
                  ? 'bg-surface-container text-on-surface border border-white/10 opacity-50 cursor-not-allowed' 
                  : 'bg-primary text-on-primary hover:opacity-90 border-t border-white/20'
                }`}
              >
                <span className="material-symbols-outlined" style={{ fontVariationSettings: "'FILL' 1" }}>
                  play_arrow
                </span>
                {isRunning ? 'Running...' : 'Start Sequence'}
              </button>
            </div>
          </div>

          {/* Run Configuration */}
          <div className="glass-panel rounded-xl p-6">
            <h3 className="font-label-md text-label-md text-on-surface-variant mb-6 flex items-center gap-2 uppercase tracking-wider">
              <span className="material-symbols-outlined text-[18px]">tune</span>
              Run Configuration
            </h3>
            
            <div className="grid grid-cols-1 md:grid-cols-2 gap-8 mb-8 pb-8 border-b border-white/5">
              <div>
                <div className="flex justify-between mb-1">
                  <label className="font-label-sm text-label-sm text-on-surface-variant">Daily Interaction Cap</label>
                  <span className="font-mono-code text-mono-code text-primary">{config.dailyCap} / 100</span>
                </div>
                <input 
                  type="range" min="1" max="100" 
                  value={config.dailyCap}
                  onChange={(e) => setConfig({...config, dailyCap: parseInt(e.target.value)})}
                  className="w-full h-1 bg-surface-container rounded-lg appearance-none cursor-pointer accent-primary" 
                />
              </div>
              <div>
                <div className="flex justify-between mb-1">
                  <label className="font-label-sm text-label-sm text-on-surface-variant">Batch Size</label>
                  <span className="font-mono-code text-mono-code text-primary">{config.batchSize}</span>
                </div>
                <input 
                  type="range" min="1" max="50" 
                  value={config.batchSize}
                  onChange={(e) => setConfig({...config, batchSize: parseInt(e.target.value)})}
                  className="w-full h-1 bg-surface-container rounded-lg appearance-none cursor-pointer accent-primary" 
                />
              </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div>
                <label className="font-label-sm text-label-sm text-on-surface-variant block mb-1">Target Persona</label>
                <div className="relative">
                  <select 
                    value={config.persona}
                    onChange={(e) => setConfig({...config, persona: e.target.value})}
                    className="appearance-none w-full bg-[#020617] border border-white/10 rounded-lg pl-3 pr-8 py-2 text-on-surface font-body-md text-sm focus:border-primary focus:ring-1 focus:ring-primary outline-none transition-all cursor-pointer"
                  >
                    <option value="AI Engineer">AI Engineer</option>
                    <option value="Software Engineer">Software Engineer</option>
                    <option value="Data Scientist">Data Scientist</option>
                    <option value="Frontend Developer">Frontend Developer</option>
                    <option value="Backend Developer">Backend Developer</option>
                    <option value="Full Stack Developer">Full Stack Developer</option>
                  </select>
                  <span className="material-symbols-outlined text-[18px] absolute right-2 top-1/2 -translate-y-1/2 text-on-surface-variant pointer-events-none">arrow_drop_down</span>
                </div>
              </div>
              <div>
                <label className="font-label-sm text-label-sm text-on-surface-variant block mb-1">Location Filter</label>
                <div className="relative">
                  <select 
                    value={config.location}
                    onChange={(e) => setConfig({...config, location: e.target.value})}
                    className="appearance-none w-full bg-[#020617] border border-white/10 rounded-lg pl-3 pr-8 py-2 text-on-surface font-body-md text-sm focus:border-primary focus:ring-1 focus:ring-primary outline-none transition-all cursor-pointer"
                  >
                    <option value="Bengaluru, India">Bengaluru, India</option>
                    <option value="Remote">Remote</option>
                    <option value="United States">United States</option>
                    <option value="San Francisco, CA">San Francisco, CA</option>
                    <option value="New York, NY">New York, NY</option>
                    <option value="London, UK">London, UK</option>
                  </select>
                  <span className="material-symbols-outlined text-[18px] absolute right-2 top-1/2 -translate-y-1/2 text-on-surface-variant pointer-events-none">arrow_drop_down</span>
                </div>
              </div>
              <div>
                <label className="font-label-sm text-label-sm text-on-surface-variant block mb-1">Date Posted</label>
                <div className="relative">
                  <select 
                    value={config.datePosted}
                    onChange={(e) => setConfig({...config, datePosted: e.target.value})}
                    className="appearance-none w-full bg-[#020617] border border-white/10 rounded-lg pl-3 pr-8 py-2 text-on-surface font-body-md text-sm focus:border-primary focus:ring-1 focus:ring-primary outline-none transition-all cursor-pointer"
                  >
                    <option value="r86400">Past 24 hours</option>
                    <option value="r604800">Past week</option>
                    <option value="r2592000">Past month</option>
                    <option value="">Any time</option>
                  </select>
                  <span className="material-symbols-outlined text-[18px] absolute right-2 top-1/2 -translate-y-1/2 text-on-surface-variant pointer-events-none">arrow_drop_down</span>
                </div>
              </div>
              <div>
                <label className="font-label-sm text-label-sm text-on-surface-variant block mb-1">Experience Level</label>
                <div className="relative">
                  <select 
                    value={config.experienceLevel}
                    onChange={(e) => setConfig({...config, experienceLevel: e.target.value})}
                    className="appearance-none w-full bg-[#020617] border border-white/10 rounded-lg pl-3 pr-8 py-2 text-on-surface font-body-md text-sm focus:border-primary focus:ring-1 focus:ring-primary outline-none transition-all cursor-pointer"
                  >
                    <option value="1">Internship</option>
                    <option value="2">Entry level</option>
                    <option value="3">Associate</option>
                    <option value="4">Mid-Senior level</option>
                    <option value="5">Director</option>
                    <option value="6">Executive</option>
                  </select>
                  <span className="material-symbols-outlined text-[18px] absolute right-2 top-1/2 -translate-y-1/2 text-on-surface-variant pointer-events-none">arrow_drop_down</span>
                </div>
              </div>
              <div>
                <label className="font-label-sm text-label-sm text-on-surface-variant block mb-1">Distance</label>
                <div className="relative">
                  <select 
                    value={config.distance}
                    onChange={(e) => setConfig({...config, distance: e.target.value})}
                    className="appearance-none w-full bg-[#020617] border border-white/10 rounded-lg pl-3 pr-8 py-2 text-on-surface font-body-md text-sm focus:border-primary focus:ring-1 focus:ring-primary outline-none transition-all cursor-pointer"
                  >
                    <option value="0">Exact location</option>
                    <option value="10">10 km</option>
                    <option value="25">25 km</option>
                    <option value="40">40 km</option>
                    <option value="80">80 km</option>
                    <option value="160">160 km</option>
                  </select>
                  <span className="material-symbols-outlined text-[18px] absolute right-2 top-1/2 -translate-y-1/2 text-on-surface-variant pointer-events-none">arrow_drop_down</span>
                </div>
              </div>
              <div>
                <label className="font-label-sm text-label-sm text-on-surface-variant block mb-1">Easy Apply</label>
                <div className="relative">
                  <select 
                    value={config.easyApply}
                    onChange={(e) => setConfig({...config, easyApply: e.target.value})}
                    className="appearance-none w-full bg-[#020617] border border-white/10 rounded-lg pl-3 pr-8 py-2 text-on-surface font-body-md text-sm focus:border-primary focus:ring-1 focus:ring-primary outline-none transition-all cursor-pointer"
                  >
                    <option value="true">Yes</option>
                    <option value="false">No</option>
                  </select>
                  <span className="material-symbols-outlined text-[18px] absolute right-2 top-1/2 -translate-y-1/2 text-on-surface-variant pointer-events-none">arrow_drop_down</span>
                </div>
              </div>
            </div>
          </div>

          {/* Daily Schedule Configuration */}
          <div className="glass-panel rounded-xl p-6">
            <div className="flex justify-between items-center mb-6">
              <h3 className="font-label-md text-label-md text-on-surface-variant flex items-center gap-2 uppercase tracking-wider">
                <span className="material-symbols-outlined text-[18px]">schedule</span>
                Daily Automation Schedule
              </h3>
              <div className="flex items-center gap-3">
                <span className="font-label-sm text-sm text-on-surface-variant">Enable Auto-Run</span>
                <button 
                  onClick={() => setConfig({...config, enabled: !config.enabled})}
                  className={`w-12 h-6 rounded-full transition-colors relative ${config.enabled ? 'bg-primary' : 'bg-surface-container-high'}`}
                >
                  <div className={`w-4 h-4 bg-white rounded-full absolute top-1 transition-all ${config.enabled ? 'left-7' : 'left-1'}`}></div>
                </button>
              </div>
            </div>
            
            <div className="flex items-end gap-4">
              <div className="flex-grow">
                <label className="font-label-sm text-label-sm text-on-surface-variant block mb-1">Execution Time (24h format)</label>
                <div className="relative">
                  <input 
                    type="time"
                    value={config.time || '10:00'}
                    onChange={(e) => setConfig({...config, time: e.target.value})}
                    disabled={!config.enabled}
                    className="w-full bg-[#020617] border border-white/10 rounded-lg px-3 py-2 text-on-surface font-body-md text-sm focus:border-primary focus:ring-1 focus:ring-primary outline-none transition-all disabled:opacity-50"
                  />
                </div>
              </div>
              <button 
                onClick={handleSaveConfig}
                className={`h-[38px] px-6 rounded-lg transition-colors font-label-md text-sm flex items-center gap-2 ${
                  saveSuccess 
                  ? 'bg-secondary/10 text-secondary border border-secondary/20' 
                  : 'bg-primary/10 text-primary border border-primary/20 hover:bg-primary/20'
                }`}
              >
                <span className="material-symbols-outlined text-[18px]">
                  {saveSuccess ? 'check' : 'save'}
                </span>
                {saveSuccess ? 'Saved!' : 'Save Config'}
              </button>
            </div>
          </div>
        </div>

        {/* Side Stats/AI Module (Right) */}
        <div className="lg:col-span-4 flex flex-col gap-6">
          <div className="glass-panel rounded-xl p-6 h-full flex flex-col relative overflow-hidden">
            <div className="absolute top-0 right-0 w-32 h-32 bg-tertiary/10 rounded-full blur-2xl"></div>
            <h3 className="font-label-md text-label-md text-on-surface-variant mb-6 flex items-center gap-2">
              <span className="material-symbols-outlined text-[18px] text-tertiary">auto_awesome</span>
              AI Optimizer
            </h3>
            
            <div className="flex-grow flex flex-col justify-center items-center text-center p-4">
              <div className="w-20 h-20 rounded-full border-2 border-dashed border-tertiary/30 flex items-center justify-center mb-4 relative animate-[spin_10s_linear_infinite]">
                <div className="absolute inset-2 rounded-full border border-tertiary/50"></div>
                <span className="material-symbols-outlined text-tertiary text-3xl animate-[spin_10s_linear_infinite_reverse]">psychology</span>
              </div>
              <h4 className="font-body-lg text-body-lg text-on-surface mb-2">Analyzing Opportunities</h4>
              <p className="font-body-md text-sm text-on-surface-variant">The AI is currently evaluating target profiles to optimize application rates.</p>
            </div>
            
            <div className="mt-auto bg-[#020617] rounded-lg p-3 border border-white/5">
              <div className="flex justify-between items-center mb-2">
                <span className="font-label-sm text-label-sm text-on-surface-variant">Success Rate Prediction</span>
                <span className="font-label-sm text-label-sm text-secondary">87%</span>
              </div>
              <div className="w-full bg-surface-container h-1.5 rounded-full overflow-hidden">
                <div className="bg-secondary h-full rounded-full" style={{ width: '87%' }}></div>
              </div>
            </div>
          </div>
        </div>

        {/* Live Execution Log (Bottom) */}
        <div className="lg:col-span-12 glass-panel rounded-xl overflow-hidden flex flex-col h-[300px]">
          <div className="bg-surface-container-high px-6 py-2 border-b border-white/5 flex justify-between items-center">
            <h3 className="font-mono-code text-mono-code text-on-surface-variant flex items-center gap-2 text-xs uppercase tracking-widest">
              <span className="material-symbols-outlined text-[16px]">terminal</span>
              Live Execution Log
            </h3>
            <div className="flex gap-2">
              <span className="w-3 h-3 rounded-full bg-error/80"></span>
              <span className="w-3 h-3 rounded-full bg-yellow-500/80"></span>
              <span className="w-3 h-3 rounded-full bg-secondary/80"></span>
            </div>
          </div>
          
          <div className="p-6 bg-[#05070a] flex-grow overflow-y-auto terminal-scroll font-mono-code text-mono-code text-xs space-y-2">
            {logs.length === 0 ? (
              <div className="text-on-surface-variant italic">No logs available. Start sequence to view execution details.</div>
            ) : (
              logs.map((log, idx) => (
                <div key={idx} className="text-primary">
                  {log}
                </div>
              ))
            )}
            {isRunning && (
              <div className="flex items-center gap-2 text-on-surface-variant animate-pulse mt-4">
                <span className="w-2 h-4 bg-primary inline-block"></span>
              </div>
            )}
          </div>
        </div>
        
      </div>
    </>
  );
};

export default Automation;
