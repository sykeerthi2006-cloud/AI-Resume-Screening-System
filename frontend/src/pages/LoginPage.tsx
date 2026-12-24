import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { AlertCircle, CheckCircle2, Lock, Mail } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { apiRequest } from '../services/api';

export function LoginPage() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [info, setInfo] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [forgotMode, setForgotMode] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setInfo('');
    setSubmitting(true);
    try {
      if (forgotMode) {
        const res = await apiRequest<{ message: string }>('/api/auth/forgot-password', {
          method: 'POST',
          body: JSON.stringify({ email }),
        });
        setInfo(res.message);
      } else {
        await login(email, password);
        navigate('/dashboard');
      }
    } catch (err: any) {
      setError(err.message || 'Authentication failed.');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="min-h-screen bg-[#F3F2EF] flex flex-col items-center justify-center p-4">
      <Link to="/" className="flex items-center gap-2 mb-6">
        <div className="w-10 h-10 rounded-md bg-[#0A66C2] text-white font-bold flex items-center justify-center text-lg">
          TS
        </div>
        <span className="font-bold text-2xl text-[#0A66C2]">
          TalentScreen<span className="text-[#191919]"> AI</span>
        </span>
      </Link>

      <div className="card w-full max-w-[400px] p-7">
        <h1 className="text-2xl font-semibold text-[#191919]">
          {forgotMode ? 'Reset password' : 'Sign in'}
        </h1>
        <p className="text-sm text-gray-500 mt-1 mb-5">
          {forgotMode
            ? 'Enter your recruiter email to receive reset guidance.'
            : 'Access your AI resume screening workspace.'}
        </p>

        {error && (
          <div className="mb-4 p-3 rounded-lg bg-red-50 border border-red-200 text-red-700 text-sm flex items-start gap-2">
            <AlertCircle className="w-4 h-4 shrink-0 mt-0.5" />
            <span>{error}</span>
          </div>
        )}
        {info && (
          <div className="mb-4 p-3 rounded-lg bg-emerald-50 border border-emerald-200 text-emerald-700 text-sm flex items-start gap-2">
            <CheckCircle2 className="w-4 h-4 shrink-0 mt-0.5" />
            <span>{info}</span>
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Work email</label>
            <div className="relative">
              <Mail className="w-4 h-4 text-gray-400 absolute left-3 top-1/2 -translate-y-1/2" />
              <input
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="recruiter@company.com"
                className="input-field pl-9"
              />
            </div>
          </div>

          {!forgotMode && (
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Password</label>
              <div className="relative">
                <Lock className="w-4 h-4 text-gray-400 absolute left-3 top-1/2 -translate-y-1/2" />
                <input
                  type="password"
                  required
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="••••••••"
                  className="input-field pl-9"
                />
              </div>
            </div>
          )}

          <div className="flex justify-end">
            <button
              type="button"
              onClick={() => {
                setForgotMode((m) => !m);
                setError('');
                setInfo('');
              }}
              className="text-xs font-semibold text-[#0A66C2] hover:underline cursor-pointer"
            >
              {forgotMode ? 'Back to sign in' : 'Forgot password?'}
            </button>
          </div>

          <button type="submit" disabled={submitting} className="btn-primary w-full py-2.5">
            {submitting ? 'Please wait...' : forgotMode ? 'Send Instructions' : 'Sign in'}
          </button>
        </form>
      </div>

      <p className="text-sm text-gray-600 mt-5">
        New to TalentScreen AI?{' '}
        <Link to="/register" className="font-semibold text-[#0A66C2] hover:underline">
          Create a recruiter account
        </Link>
      </p>
    </div>
  );
}
