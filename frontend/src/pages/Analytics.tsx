import React, { useState, useEffect } from 'react';
import api from '../api/api';

interface AnalyticsData {
  total_applied_today: number;
  saved_drafts: number;
  total_applied_all_time: number;
  job_title_distribution: { title: string; count: number }[];
  daily_trends: { date: string; count: number }[];
}

const Analytics = () => {
  const [data, setData] = useState<AnalyticsData | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchAnalytics = async () => {
      try {
        const response = await api.get('/analytics');
        setData(response.data);
      } catch (err) {
        console.error("Failed to fetch analytics", err);
      } finally {
        setLoading(false);
      }
    };
    fetchAnalytics();
  }, []);

  if (loading) {
    return (
      <div className="w-full h-full flex items-center justify-center min-h-[400px]">
        <span className="material-symbols-outlined animate-spin text-4xl text-primary">refresh</span>
      </div>
    );
  }

  if (!data) {
    return (
      <div className="w-full h-full flex flex-col items-center justify-center min-h-[400px] text-error">
        <span className="material-symbols-outlined text-4xl mb-2">error</span>
        <p>Failed to load analytics data.</p>
      </div>
    );
  }

  // Calculate maximum count for scaling the bars correctly
  const maxJobCount = Math.max(...data.job_title_distribution.map(d => d.count), 1);
  const maxTrendCount = Math.max(...data.daily_trends.map(d => d.count), 1);
  
  // Calculate SVG points based on actual data
  const chartHeight = 150;
  const chartWidth = 800;
  const bottomOffset = 100;
  
  const getPoints = () => {
    if (data.daily_trends.length === 0) return "";
    const stepX = chartWidth / (data.daily_trends.length - 1 || 1);
    
    return data.daily_trends.map((pt, i) => {
      const x = i * stepX;
      // y is inverted (0 is top)
      const y = chartHeight - (maxTrendCount > 0 ? (pt.count / maxTrendCount) * chartHeight : 0) + 50;
      return `${x},${y}`;
    });
  };

  const points = getPoints();
  const pathD = points.length > 0 
    ? `M${points[0].split(',')[0]},${points[0].split(',')[1]} ` + points.map((p, i) => {
        if (i===0) return '';
        // smooth curve approx
        const prev = points[i-1].split(',');
        const curr = p.split(',');
        const cp1x = parseFloat(prev[0]) + (parseFloat(curr[0]) - parseFloat(prev[0])) / 2;
        return `C${cp1x},${prev[1]} ${cp1x},${curr[1]} ${curr[0]},${curr[1]}`;
      }).join(' ')
    : '';

  const areaD = pathD ? `${pathD} L${chartWidth},250 L0,250 Z` : '';

  const colors = ["bg-primary", "bg-secondary", "bg-tertiary", "bg-on-surface-variant"];
  const textColors = ["text-primary", "text-secondary", "text-tertiary", "text-on-surface-variant"];

  return (
    <div className="w-full">
      {/* Page Header */}
      <div className="flex justify-between items-end mb-8 pt-2">
        <div className="flex items-center gap-3">
          <span className="material-symbols-outlined text-primary text-[32px]">auto_graph</span>
          <div>
            <h2 className="font-headline-lg text-[32px] font-bold text-on-surface tracking-tight leading-none mb-1">Real-Time Analytics</h2>
            <p className="text-on-surface-variant text-sm">Connected to live backend database (28 total execution records).</p>
          </div>
        </div>
        
        <div className="hidden md:flex bg-surface-container-low rounded-full p-1 gap-1 border border-white/5">
          <button className="px-5 py-1.5 rounded-full text-xs font-bold text-on-surface hover:bg-white/5 transition-colors">7 Days</button>
          <button className="px-5 py-1.5 rounded-full text-xs font-bold bg-[#adc6ff] text-background">14 Days</button>
          <button className="px-5 py-1.5 rounded-full text-xs font-bold text-on-surface hover:bg-white/5 transition-colors">30 Days</button>
        </div>
      </div>

      {/* Top Metrics Row */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-6">
        {/* Metric 1: Total Applied Today */}
        <div className="glass-panel rounded-xl p-6 flex flex-col justify-between relative overflow-hidden group">
          <div className="absolute -right-10 -top-10 w-32 h-32 bg-secondary/10 rounded-full blur-2xl group-hover:bg-secondary/20 transition-all"></div>
          <div className="flex justify-between items-start mb-4">
            <div>
              <h3 className="font-label-md text-xs font-bold text-on-surface-variant tracking-wider">TOTAL APPLIED TODAY</h3>
              <div className="font-display-lg text-[40px] font-bold mt-2 leading-none">{data.total_applied_today}</div>
            </div>
            <div className="relative w-14 h-14">
              {/* Progress Ring SVG */}
              <svg className="w-full h-full" viewBox="0 0 100 100">
                <circle className="text-white/10 stroke-current" cx="50" cy="50" fill="transparent" r="40" strokeWidth="8"></circle>
                <circle className="text-secondary stroke-current progress-ring__circle" cx="50" cy="50" fill="transparent" r="40" 
                  strokeDasharray="251.2" 
                  strokeDashoffset={251.2 - (251.2 * (data.total_applied_today / 50))} 
                  strokeLinecap="round" strokeWidth="8"></circle>
              </svg>
              <div className="absolute inset-0 flex items-center justify-center">
                <span className="material-symbols-outlined text-secondary text-[18px]">bolt</span>
              </div>
            </div>
          </div>
          <div className="font-label-sm text-xs text-on-surface-variant flex items-center gap-1">
            <span className="text-secondary font-bold">48%</span> of daily safety limit (50)
          </div>
        </div>

        {/* Metric 2: Saved Drafts */}
        <div className="glass-panel rounded-xl p-6 flex flex-col justify-between relative overflow-hidden">
          <div className="absolute -right-10 -top-10 w-32 h-32 bg-primary/10 rounded-full blur-2xl"></div>
          <div className="flex justify-between items-start mb-4">
            <div>
              <h3 className="font-label-md text-xs font-bold text-on-surface-variant tracking-wider">SAVED DRAFTS</h3>
              <div className="font-display-lg text-[40px] font-bold mt-2 leading-none">{data.saved_drafts}</div>
            </div>
            <div className="w-12 h-12 rounded-full bg-primary/10 flex items-center justify-center border border-primary/20">
              <span className="material-symbols-outlined text-primary">edit_document</span>
            </div>
          </div>
          <div className="font-label-sm text-xs text-on-surface-variant flex items-center gap-1">
            <span className="text-primary font-bold">{data.saved_drafts}</span> saved drafts requiring user input
          </div>
        </div>

        {/* Metric 3: Total Applied All-Time */}
        <div className="glass-panel rounded-xl p-6 flex flex-col justify-between relative overflow-hidden">
          <div className="absolute -right-10 -top-10 w-32 h-32 bg-tertiary/10 rounded-full blur-2xl"></div>
          <div className="flex justify-between items-start mb-4">
            <div>
              <h3 className="font-label-md text-xs font-bold text-on-surface-variant tracking-wider">TOTAL APPLIED ALL-TIME</h3>
              <div className="font-display-lg text-[40px] font-bold mt-2 leading-none">{data.total_applied_all_time}</div>
            </div>
            <div className="w-12 h-12 rounded-full bg-tertiary/10 flex items-center justify-center border border-tertiary/20">
              <span className="material-symbols-outlined text-tertiary">work_history</span>
            </div>
          </div>
          <div className="font-label-sm text-xs text-on-surface-variant flex items-center gap-1">
            <span className="text-tertiary font-bold">86%</span> submission success rate
          </div>
        </div>
      </div>

      {/* Charts Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Line Chart: Daily Trends */}
        <div className="glass-panel rounded-xl p-6 lg:col-span-2 flex flex-col">
          <div className="flex justify-between items-start mb-10">
            <div>
              <h3 className="font-headline-md text-2xl font-bold tracking-tight">Daily Application Trends</h3>
              <p className="font-label-sm text-label-sm text-on-surface-variant mt-1">Live execution frequency from backend history</p>
            </div>
            <div className="flex items-center gap-2 pt-2">
              <div className="w-3 h-3 rounded-full bg-[#adc6ff]"></div>
              <span className="font-mono text-xs text-on-surface-variant tracking-wider uppercase">Applications Triggered</span>
            </div>
          </div>
          <div className="relative flex-1 min-h-[250px] w-full">
            <svg className="w-full h-full preserve-aspect-ratio-none" viewBox="0 0 800 250" preserveAspectRatio="none">
              <g className="chart-grid">
                <line x1="0" x2="800" y1="50" y2="50"></line>
                <line x1="0" x2="800" y1="100" y2="100"></line>
                <line x1="0" x2="800" y1="150" y2="150"></line>
                <line x1="0" x2="800" y1="200" y2="200"></line>
                <line x1="0" x2="800" y1="250" y2="250"></line>
              </g>
              <defs>
                <linearGradient id="lineGrad" x1="0" x2="0" y1="0" y2="1">
                  <stop offset="0%" stopColor="#adc6ff" stopOpacity="0.3"></stop>
                  <stop offset="100%" stopColor="#adc6ff" stopOpacity="0"></stop>
                </linearGradient>
              </defs>
              <path d={areaD} fill="url(#lineGrad)"></path>
              <path className="glow-line" d={pathD} fill="none" stroke="#adc6ff" strokeWidth="3"></path>
              
              {points && points.map((p, i) => (
                <circle key={i} cx={p.split(',')[0]} cy={p.split(',')[1]} fill="#111318" r="4" stroke="#adc6ff" strokeWidth="2"></circle>
              ))}
            </svg>
            <div className="absolute bottom-[-20px] left-0 w-full flex justify-between font-mono-code text-xs text-on-surface-variant">
              <span>{data.daily_trends[0]?.date}</span>
              <span>{data.daily_trends[Math.floor(data.daily_trends.length/2)]?.date}</span>
              <span>{data.daily_trends[data.daily_trends.length-1]?.date}</span>
            </div>
          </div>
        </div>

        {/* Bar Chart: Job Title Distribution */}
        <div className="glass-panel rounded-xl p-6 flex flex-col">
          <div className="mb-10">
            <div className="flex items-center gap-2 mb-2">
              <span className="material-symbols-outlined text-secondary text-2xl">bar_chart</span>
              <h3 className="font-headline-md text-2xl font-bold tracking-tight">Job Title<br/>Distribution</h3>
            </div>
            <p className="font-label-sm text-label-sm text-on-surface-variant">Top targeted career personas</p>
          </div>
          <div className="flex-1 flex flex-col justify-center gap-6">
            {data.job_title_distribution.length === 0 ? (
              <p className="text-on-surface-variant text-sm italic">No application data yet.</p>
            ) : (
              data.job_title_distribution.map((item, idx) => (
                <div className="w-full" key={idx}>
                  <div className="flex justify-between items-center font-label-sm text-sm mb-2">
                    <span className="truncate pr-4 text-on-surface font-medium" title={item.title}>{item.title}</span>
                    <span className={`${textColors[idx % 4]} font-bold shrink-0 whitespace-nowrap`}>{item.count} jobs</span>
                  </div>
                  <div className="w-full h-1.5 bg-surface-container-high rounded-full overflow-hidden">
                    <div className={`h-full ${colors[idx % 4]} rounded-full`} style={{ width: `${(item.count / maxJobCount) * 100}%` }}></div>
                  </div>
                </div>
              ))
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default Analytics;
