import React, { useState, useEffect } from 'react';
import api from '../api/api';

const Settings = () => {
  const [activeTab, setActiveTab] = useState<'ai' | 'schedule'>('ai');
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState('');

  const [aiSettings, setAiSettings] = useState({
    GROQ_API_KEY: '',
    LLM_PROVIDER: 'groq',
    GROQ_MODEL: 'llama-3.3-70b-versatile',
    GEMINI_MODEL: 'gemini-2.5-flash',
    OPENAI_MODEL: 'gpt-4o-mini'
  });

  const [scheduleSettings, setScheduleSettings] = useState({
    enabled: false,
    time: '10:00',
    persona: 'AI Engineer',
    location: 'Bengaluru, India',
    datePosted: 'r86400',
    experienceLevel: '2',
    distance: '25',
    dailyCap: 45,
    batchSize: 15
  });

  useEffect(() => {
    const fetchSettings = async () => {
      try {
        const [aiRes, scheduleRes] = await Promise.all([
          api.get('/settings'),
          api.get('/schedule')
        ]);
        setAiSettings(aiRes.data);
        setScheduleSettings(scheduleRes.data);
      } catch (e) {
        console.error(e);
      } finally {
        setLoading(false);
      }
    };
    fetchSettings();
  }, []);

  const handleSaveAi = async () => {
    setSaving(true);
    setMessage('');
    try {
      await api.post('/settings', aiSettings);
      setMessage('AI Settings saved successfully.');
    } catch (e) {
      setMessage('Failed to save AI Settings.');
    } finally {
      setSaving(false);
      setTimeout(() => setMessage(''), 3000);
    }
  };

  const handleSaveSchedule = async () => {
    setSaving(true);
    setMessage('');
    try {
      await api.post('/schedule', scheduleSettings);
      setMessage('Schedule saved successfully.');
    } catch (e) {
      setMessage('Failed to save Schedule.');
    } finally {
      setSaving(false);
      setTimeout(() => setMessage(''), 3000);
    }
  };

  if (loading) {
    return (
      <div className="flex justify-center items-center h-full flex-grow">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary"></div>
      </div>
    );
  }

  return (
    <div className="glass-panel rounded-xl flex flex-col flex-grow relative overflow-hidden p-6">
      <div className="absolute -top-20 -right-20 w-64 h-64 bg-tertiary/10 rounded-full blur-3xl pointer-events-none"></div>
      
      <div className="mb-6 flex justify-between items-end border-b border-white/5 pb-4">
        <div>
          <h2 className="font-headline-md text-headline-md text-on-surface mb-1">System Configuration</h2>
          <p className="font-label-sm text-label-sm text-on-surface-variant">Manage AI providers and background scheduling</p>
        </div>
        
        <div className="flex bg-surface-container rounded-lg p-1 border border-white/5">
          <button 
            onClick={() => setActiveTab('ai')}
            className={`px-4 py-2 rounded-md text-sm font-label-md transition-all ${activeTab === 'ai' ? 'bg-surface-variant text-on-surface shadow-sm' : 'text-on-surface-variant hover:text-on-surface'}`}
          >
            AI Models
          </button>
          <button 
            onClick={() => setActiveTab('schedule')}
            className={`px-4 py-2 rounded-md text-sm font-label-md transition-all ${activeTab === 'schedule' ? 'bg-surface-variant text-on-surface shadow-sm' : 'text-on-surface-variant hover:text-on-surface'}`}
          >
            Schedule
          </button>
        </div>
      </div>

      {message && (
        <div className="bg-primary/20 border border-primary/50 text-primary p-3 rounded-lg mb-6 font-label-sm flex justify-between items-center">
          {message}
          <button onClick={() => setMessage('')} className="material-symbols-outlined text-[18px]">close</button>
        </div>
      )}

      {activeTab === 'ai' && (
        <div className="space-y-6 max-w-3xl">
          <div className="bg-[#020617] p-6 rounded-lg border border-white/5">
            <h3 className="text-on-surface font-label-md mb-4 flex items-center gap-2">
              <span className="material-symbols-outlined text-primary text-[20px]">api</span>
              Provider Settings
            </h3>
            
            <div className="space-y-4">
              <div>
                <label className="block text-on-surface-variant font-label-sm mb-1">LLM Provider</label>
                <select 
                  value={aiSettings.LLM_PROVIDER}
                  onChange={(e) => setAiSettings({...aiSettings, LLM_PROVIDER: e.target.value})}
                  className="w-full bg-surface-container border border-white/10 rounded-lg px-3 py-2 text-on-surface font-body-md text-sm outline-none"
                >
                  <option value="groq">Groq</option>
                  <option value="gemini">Google Gemini</option>
                  <option value="openai">OpenAI</option>
                </select>
              </div>

              <div>
                <label className="block text-on-surface-variant font-label-sm mb-1">Groq API Key</label>
                <input 
                  type="password"
                  value={aiSettings.GROQ_API_KEY}
                  onChange={(e) => setAiSettings({...aiSettings, GROQ_API_KEY: e.target.value})}
                  className="w-full bg-surface-container border border-white/10 rounded-lg px-3 py-2 text-on-surface font-body-md text-sm outline-none"
                  placeholder="gsk_..."
                />
              </div>
            </div>
          </div>

          <div className="bg-[#020617] p-6 rounded-lg border border-white/5">
            <h3 className="text-on-surface font-label-md mb-4 flex items-center gap-2">
              <span className="material-symbols-outlined text-tertiary text-[20px]">model_training</span>
              Model Selection
            </h3>
            
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="block text-on-surface-variant font-label-sm mb-1">Groq Model</label>
                <input 
                  value={aiSettings.GROQ_MODEL}
                  onChange={(e) => setAiSettings({...aiSettings, GROQ_MODEL: e.target.value})}
                  className="w-full bg-surface-container border border-white/10 rounded-lg px-3 py-2 text-on-surface font-body-md text-sm outline-none"
                />
              </div>
              <div>
                <label className="block text-on-surface-variant font-label-sm mb-1">Gemini Model</label>
                <input 
                  value={aiSettings.GEMINI_MODEL}
                  onChange={(e) => setAiSettings({...aiSettings, GEMINI_MODEL: e.target.value})}
                  className="w-full bg-surface-container border border-white/10 rounded-lg px-3 py-2 text-on-surface font-body-md text-sm outline-none"
                />
              </div>
              <div className="md:col-span-2">
                <label className="block text-on-surface-variant font-label-sm mb-1">OpenAI Model</label>
                <input 
                  value={aiSettings.OPENAI_MODEL}
                  onChange={(e) => setAiSettings({...aiSettings, OPENAI_MODEL: e.target.value})}
                  className="w-full bg-surface-container border border-white/10 rounded-lg px-3 py-2 text-on-surface font-body-md text-sm outline-none"
                />
              </div>
            </div>
          </div>
          
          <div className="flex justify-end">
            <button 
              onClick={handleSaveAi}
              disabled={saving}
              className="bg-primary text-on-primary px-6 py-2 rounded-lg font-bold font-label-md hover:opacity-90 disabled:opacity-50 flex items-center gap-2 shadow-[0_0_15px_rgba(173,198,255,0.3)]"
            >
              {saving ? 'Saving...' : 'Save AI Configuration'}
            </button>
          </div>
        </div>
      )}

      {activeTab === 'schedule' && (
        <div className="space-y-6 max-w-3xl">
          <div className="bg-[#020617] p-6 rounded-lg border border-white/5">
            <div className="flex items-center justify-between mb-6">
              <h3 className="text-on-surface font-label-md flex items-center gap-2">
                <span className="material-symbols-outlined text-secondary text-[20px]">schedule</span>
                Background Worker
              </h3>
              
              <label className="relative inline-flex items-center cursor-pointer">
                <input 
                  type="checkbox" 
                  className="sr-only peer"
                  checked={scheduleSettings.enabled}
                  onChange={(e) => setScheduleSettings({...scheduleSettings, enabled: e.target.checked})}
                />
                <div className="w-11 h-6 bg-surface-container peer-focus:outline-none rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-on-surface-variant after:border-gray-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-secondary peer-checked:after:bg-white"></div>
                <span className="ml-3 text-sm font-label-sm text-on-surface-variant">
                  {scheduleSettings.enabled ? 'Enabled' : 'Disabled'}
                </span>
              </label>
            </div>
            
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div className="md:col-span-2">
                <label className="block text-on-surface-variant font-label-sm mb-1">Execution Time (24h)</label>
                <input 
                  type="time"
                  value={scheduleSettings.time}
                  onChange={(e) => setScheduleSettings({...scheduleSettings, time: e.target.value})}
                  className="w-full bg-surface-container border border-white/10 rounded-lg px-3 py-2 text-on-surface font-body-md text-sm outline-none"
                />
              </div>
              
              <div>
                <label className="block text-on-surface-variant font-label-sm mb-1">Persona</label>
                <input 
                  value={scheduleSettings.persona}
                  onChange={(e) => setScheduleSettings({...scheduleSettings, persona: e.target.value})}
                  className="w-full bg-surface-container border border-white/10 rounded-lg px-3 py-2 text-on-surface font-body-md text-sm outline-none"
                />
              </div>
              
              <div>
                <label className="block text-on-surface-variant font-label-sm mb-1">Location</label>
                <input 
                  value={scheduleSettings.location}
                  onChange={(e) => setScheduleSettings({...scheduleSettings, location: e.target.value})}
                  className="w-full bg-surface-container border border-white/10 rounded-lg px-3 py-2 text-on-surface font-body-md text-sm outline-none"
                />
              </div>
            </div>
          </div>
          
          <div className="flex justify-end">
            <button 
              onClick={handleSaveSchedule}
              disabled={saving}
              className="bg-primary text-on-primary px-6 py-2 rounded-lg font-bold font-label-md hover:opacity-90 disabled:opacity-50 flex items-center gap-2 shadow-[0_0_15px_rgba(173,198,255,0.3)]"
            >
              {saving ? 'Saving...' : 'Save Schedule'}
            </button>
          </div>
        </div>
      )}

    </div>
  );
};

export default Settings;
