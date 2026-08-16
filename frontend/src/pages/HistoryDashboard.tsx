import React, { useEffect, useState } from 'react';
import api from '../api/api';

interface ApplicationRecord {
  timestamp: string;
  job_title: string;
  company: string;
  job_url: string;
  status: string;
  reason: string;
}

const HistoryDashboard = () => {
  const [history, setHistory] = useState<ApplicationRecord[]>([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState<string>('All');

  const filteredHistory = history.filter(record => {
    if (filter === 'All') return true;
    if (filter === 'Applied' && !record.status?.toLowerCase().includes('fail') && !record.status?.toLowerCase().includes('draft')) return true;
    if (filter === 'Failed' && record.status?.toLowerCase().includes('fail')) return true;
    if (filter === 'Draft' && record.status?.toLowerCase().includes('draft')) return true;
    return false;
  });

  const handleExport = () => {
    if (filteredHistory.length === 0) return;
    const headers = ['Timestamp', 'Job Title', 'Company', 'Status', 'Reason', 'Job URL'];
    const csvRows = [headers.join(',')];
    
    for (const row of filteredHistory) {
      const values = [
        row.timestamp,
        row.job_title,
        row.company,
        row.status,
        row.reason,
        row.job_url
      ].map(val => `"${String(val || '').replace(/"/g, '""')}"`);
      csvRows.push(values.join(','));
    }
    
    const blob = new Blob([csvRows.join('\n')], { type: 'text/csv' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `nexus_history_${new Date().toISOString().split('T')[0]}.csv`;
    a.click();
    URL.revokeObjectURL(url);
  };

  useEffect(() => {
    const fetchHistory = async () => {
      try {
        const res = await api.get('/history');
        setHistory(res.data);
      } catch (e) {
        console.error("Error fetching history", e);
      } finally {
        setLoading(false);
      }
    };
    fetchHistory();
  }, []);

  return (
    <div className="glass-panel rounded-xl flex flex-col flex-grow relative overflow-hidden">
      <div className="absolute top-0 right-1/4 w-96 h-96 bg-primary/5 rounded-full blur-3xl pointer-events-none"></div>
      
      {/* Header */}
      <div className="px-6 py-10 border-b border-white/5 flex flex-wrap gap-4 justify-between items-center bg-surface-container-low/50">
        <div>
          <h2 className="font-headline-md text-headline-md text-on-surface">Application History</h2>
          <p className="font-label-sm text-label-sm text-on-surface-variant mt-1">Review AI-submitted applications and status updates</p>
        </div>
        
        <div className="flex gap-2">
          <div className="relative">
            <select
              value={filter}
              onChange={(e) => setFilter(e.target.value)}
              className="appearance-none h-10 pl-9 pr-8 rounded-lg bg-surface-container border border-white/10 hover:bg-white/5 transition-colors text-on-surface-variant font-label-md outline-none cursor-pointer focus:border-primary"
            >
              <option value="All">All Statuses</option>
              <option value="Applied">Applied</option>
              <option value="Failed">Failed</option>
              <option value="Draft">Drafts</option>
            </select>
            <span className="material-symbols-outlined text-[18px] absolute left-3 top-1/2 -translate-y-1/2 text-on-surface-variant pointer-events-none">filter_list</span>
            <span className="material-symbols-outlined text-[18px] absolute right-2 top-1/2 -translate-y-1/2 text-on-surface-variant pointer-events-none">arrow_drop_down</span>
          </div>
          <button 
            onClick={handleExport}
            disabled={filteredHistory.length === 0}
            className="h-10 px-4 rounded-lg bg-surface-container border border-white/10 hover:bg-white/5 transition-colors flex items-center gap-2 text-on-surface-variant font-label-md disabled:opacity-50 disabled:cursor-not-allowed"
          >
            <span className="material-symbols-outlined text-[18px]">download</span>
            Export
          </button>
        </div>
      </div>
      
      {/* Table */}
      <div className="flex-grow overflow-auto terminal-scroll p-6">
        {loading ? (
          <div className="flex justify-center items-center h-full">
            <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary"></div>
          </div>
        ) : history.length === 0 ? (
          <div className="flex flex-col items-center justify-center h-full text-on-surface-variant p-8 text-center">
            <span className="material-symbols-outlined text-4xl mb-4 opacity-50">history_toggle_off</span>
            <p className="font-body-lg">No application history found.</p>
            <p className="text-sm mt-2 opacity-70">Start a campaign to see applications here.</p>
          </div>
        ) : (
          <table className="w-full text-left border-collapse">
            <thead>
              <tr className="border-b border-white/5 text-on-surface font-bold text-sm">
                <th className="pb-4 px-4 font-bold w-[20%]">Timestamp</th>
                <th className="pb-4 px-4 font-bold w-[15%]">Company</th>
                <th className="pb-4 px-4 font-bold w-[30%]">Job Title</th>
                <th className="pb-4 px-4 font-bold w-[10%]">Status</th>
                <th className="pb-4 px-4 font-bold w-[25%]">Reason</th>
              </tr>
            </thead>
            <tbody className="font-body-md text-sm">
              {filteredHistory.length === 0 ? (
                <tr>
                  <td colSpan={5} className="py-12 text-center text-on-surface-variant">
                    No applications match the selected filter.
                  </td>
                </tr>
              ) : filteredHistory.map((record, idx) => (
                <tr key={idx} className="border-b border-white/5 hover:bg-white/[0.02] transition-colors">
                  <td className="py-6 px-4 whitespace-nowrap text-on-surface-variant">{record.timestamp || '-'}</td>
                  <td className="py-6 px-4 text-on-surface font-medium leading-tight">{record.company || 'Unknown Company'}</td>
                  <td className="py-6 px-4 text-[#93c5fd] font-medium">
                    {record.job_url ? (
                      <a href={record.job_url} target="_blank" rel="noreferrer" className="hover:underline hover:text-primary transition-colors cursor-pointer">
                        {record.job_title || '-'}
                      </a>
                    ) : (
                      record.job_title || '-'
                    )}
                  </td>
                  <td className="py-6 px-4">
                    {record.status?.toLowerCase().includes('fail') ? (
                      <span className="px-3 py-1 rounded-full bg-[#7f1d1d]/80 border border-[#7f1d1d] text-[#fca5a5] text-[11px] font-bold tracking-wider uppercase">
                        FAILED
                      </span>
                    ) : record.status?.toLowerCase().includes('draft') ? (
                      <span className="px-3 py-1 rounded-full bg-surface-container-high border border-white/20 text-on-surface-variant text-[11px] font-bold tracking-wider uppercase">
                        DRAFT
                      </span>
                    ) : (
                      <span className="px-3 py-1 rounded-full bg-[#064e3b]/80 border border-[#064e3b] text-[#34d399] text-[11px] font-bold tracking-wider uppercase">
                        APPLIED
                      </span>
                    )}
                  </td>
                  <td 
                    className="py-6 px-4 text-on-surface-variant max-w-[300px] truncate" 
                    title={record.reason || 'Successfully submitted application'}
                  >
                    {record.reason || 'Successfully submitted application'}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
};

export default HistoryDashboard;
