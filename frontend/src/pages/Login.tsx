import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import api from '../api/api';

const Login = () => {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const { login } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setIsLoading(true);

    try {
      const response = await api.post('/login', { email, password });
      if (response.data.status === 'success') {
        login(response.data.token, response.data.user);
        navigate('/');
      }
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to login');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-background p-4 relative overflow-hidden">
      <div className="absolute -top-40 -left-40 w-96 h-96 bg-primary/20 rounded-full blur-[100px]"></div>
      <div className="absolute -bottom-40 -right-40 w-96 h-96 bg-tertiary-container/10 rounded-full blur-[100px]"></div>
      
      <div className="glass-panel p-10 rounded-2xl w-full max-w-md relative z-10 border border-white/10 shadow-2xl bg-[#0f172a]/80">
        <div className="text-center mb-10 flex flex-col items-center">
          <div className="w-16 h-16 rounded-2xl bg-gradient-to-br from-[#86efac] to-[#3b82f6] flex items-center justify-center mb-6 shadow-[0_0_20px_rgba(134,239,172,0.4)]">
            <span className="material-symbols-outlined text-white text-3xl">auto_awesome</span>
          </div>
          <h1 className="font-display-lg text-3xl font-bold text-white mb-2">HireMe AI Dashboard</h1>
          <p className="text-on-surface-variant font-label-sm tracking-widest uppercase opacity-70">Secure Member Authentication</p>
        </div>

        {error && (
          <div className="bg-error-container/20 border border-error/50 text-error p-3 rounded-lg mb-6 font-label-sm">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-5">
          <div>
            <label className="block text-on-surface-variant font-label-sm mb-2 opacity-80">Email Address</label>
            <div className="relative">
              <span className="material-symbols-outlined absolute left-4 top-1/2 -translate-y-1/2 text-on-surface-variant opacity-50">mail</span>
              <input
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="w-full bg-[#f1f5f9] text-[#0f172a] border border-transparent rounded-xl pl-12 pr-4 py-3 focus:border-primary focus:ring-2 focus:ring-primary/20 outline-none transition-all font-medium"
                placeholder="vtemp4957@gmail.com"
              />
            </div>
          </div>
          <div>
            <label className="block text-on-surface-variant font-label-sm mb-2 opacity-80">Password</label>
            <div className="relative">
              <span className="material-symbols-outlined absolute left-4 top-1/2 -translate-y-1/2 text-on-surface-variant opacity-50">lock</span>
              <input
                type="password"
                required
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="w-full bg-[#f1f5f9] text-[#0f172a] border border-transparent rounded-xl pl-12 pr-4 py-3 focus:border-primary focus:ring-2 focus:ring-primary/20 outline-none transition-all font-medium"
                placeholder="••••••••"
              />
            </div>
          </div>
          <button
            type="submit"
            disabled={isLoading}
            className="w-full bg-[#bfdbfe] text-[#1e3a8a] py-3.5 rounded-xl font-bold font-label-md mt-8 hover:bg-[#93c5fd] transition-colors disabled:opacity-50 flex items-center justify-center gap-2"
          >
            {isLoading ? (
              <span className="material-symbols-outlined animate-spin">refresh</span>
            ) : (
              <>
                <span className="material-symbols-outlined text-[20px]">lock_open</span>
                Sign In to Dashboard
              </>
            )}
          </button>
        </form>
        
        <p className="mt-8 text-center text-on-surface-variant font-label-sm opacity-80">
          Don't have an account? <Link to="/signup" className="text-[#bfdbfe] hover:underline font-medium">Sign up</Link>
        </p>
      </div>
    </div>
  );
};

export default Login;
