import { useState } from 'react';
import { CheckCircle2, Save } from 'lucide-react';
import { Layout } from '../components/Layout';
import { useAuth } from '../context/AuthContext';
import { apiRequest } from '../services/api';

const WEIGHT_LABELS: Record<string, string> = {
  technical_skills: 'Technical Skills Match',
  work_experience: 'Relevant Work Experience',
  education: 'Educational Qualification',
  projects_internships: 'Projects & Internships',
  certifications_additional: 'Certifications & Additional',
  semantic_similarity: 'JD Semantic Similarity',
};

export function SettingsPage() {
  const { user, refreshUser } = useAuth();
  const [profile, setProfile] = useState({
    full_name: user?.full_name || '',
    title: user?.title || '',
    company_name: user?.company_name || '',
    department: user?.department || '',
    location: user?.location || '',
    phone: user?.phone || '',
    bio: user?.bio || '',
  });
  const [weights, setWeights] = useState<Record<string, number>>(
    user?.default_weights || {
      technical_skills: 35,
      work_experience: 20,
      education: 15,
      projects_internships: 15,
      certifications_additional: 10,
      semantic_similarity: 5,
    }
  );
  const [thresholds, setThresholds] = useState<Record<string, number>>(
    user?.default_thresholds || { excellent: 85, strong: 70, moderate: 50 }
  );
  const [passwords, setPasswords] = useState({ current_password: '', new_password: '' });
  const [msg, setMsg] = useState('');
  const [err, setErr] = useState('');

  const saveProfile = async (e: React.FormEvent) => {
    e.preventDefault();
    setMsg('');
    setErr('');
    try {
      await apiRequest('/api/auth/profile', {
        method: 'PUT',
        body: JSON.stringify({ ...profile, default_weights: weights, default_thresholds: thresholds }),
      });
      await refreshUser();
      setMsg('Profile and default scoring configuration saved.');
    } catch (e: any) {
      setErr(e.message);
    }
  };

  const changePassword = async (e: React.FormEvent) => {
    e.preventDefault();
    setMsg('');
    setErr('');
    try {
      await apiRequest('/api/auth/change-password', {
        method: 'POST',
        body: JSON.stringify(passwords),
      });
      setPasswords({ current_password: '', new_password: '' });
      setMsg('Password updated successfully.');
    } catch (e: any) {
      setErr(e.message);
    }
  };

  return (
    <Layout>
      <div className="max-w-4xl mx-auto space-y-5">
        <div>
          <h1 className="text-2xl font-bold text-[#191919]">Recruiter Profile & Settings</h1>
          <p className="text-sm text-gray-600">
            Update your profile details, default AI scoring weights, and match category thresholds.
          </p>
        </div>

        {msg && (
          <div className="p-3 rounded-lg bg-emerald-50 border border-emerald-200 text-emerald-700 text-sm flex items-center gap-2">
            <CheckCircle2 className="w-4 h-4" /> {msg}
          </div>
        )}
        {err && (
          <div className="p-3 rounded-lg bg-red-50 border border-red-200 text-red-700 text-sm">{err}</div>
        )}

        <form onSubmit={saveProfile} className="space-y-5">
          <div className="card p-6 space-y-4">
            <h2 className="font-semibold text-[#191919] border-b border-gray-100 pb-2">Profile Information</h2>
            <div className="grid sm:grid-cols-2 gap-4">
              <div>
                <label className="block text-xs font-medium text-gray-600 mb-1">Full name</label>
                <input
                  value={profile.full_name}
                  onChange={(e) => setProfile({ ...profile, full_name: e.target.value })}
                  className="input-field"
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-gray-600 mb-1">Title</label>
                <input
                  value={profile.title}
                  onChange={(e) => setProfile({ ...profile, title: e.target.value })}
                  className="input-field"
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-gray-600 mb-1">Company</label>
                <input
                  value={profile.company_name}
                  onChange={(e) => setProfile({ ...profile, company_name: e.target.value })}
                  className="input-field"
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-gray-600 mb-1">Department</label>
                <input
                  value={profile.department}
                  onChange={(e) => setProfile({ ...profile, department: e.target.value })}
                  className="input-field"
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-gray-600 mb-1">Location</label>
                <input
                  value={profile.location}
                  onChange={(e) => setProfile({ ...profile, location: e.target.value })}
                  className="input-field"
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-gray-600 mb-1">Phone</label>
                <input
                  value={profile.phone}
                  onChange={(e) => setProfile({ ...profile, phone: e.target.value })}
                  className="input-field"
                />
              </div>
            </div>
          </div>

          <div className="grid md:grid-cols-2 gap-5">
            <div className="card p-6 space-y-3">
              <h2 className="font-semibold text-[#191919] border-b border-gray-100 pb-2">
                Default Scoring Weights
              </h2>
              {Object.keys(WEIGHT_LABELS).map((k) => (
                <div key={k}>
                  <div className="flex justify-between text-xs mb-1">
                    <span>{WEIGHT_LABELS[k]}</span>
                    <span className="font-bold">{weights[k] ?? 0}%</span>
                  </div>
                  <input
                    type="range"
                    min={0}
                    max={60}
                    step={5}
                    value={weights[k] ?? 0}
                    onChange={(e) => setWeights({ ...weights, [k]: Number(e.target.value) })}
                    className="w-full accent-[#0A66C2]"
                  />
                </div>
              ))}
            </div>

            <div className="card p-6 space-y-4">
              <h2 className="font-semibold text-[#191919] border-b border-gray-100 pb-2">
                Match Category Thresholds
              </h2>
              <div>
                <label className="block text-xs font-medium text-gray-600 mb-1">Excellent Match (≥)</label>
                <input
                  type="number"
                  value={thresholds.excellent}
                  onChange={(e) => setThresholds({ ...thresholds, excellent: Number(e.target.value) })}
                  className="input-field"
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-gray-600 mb-1">Strong Match (≥)</label>
                <input
                  type="number"
                  value={thresholds.strong}
                  onChange={(e) => setThresholds({ ...thresholds, strong: Number(e.target.value) })}
                  className="input-field"
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-gray-600 mb-1">Moderate Match (≥)</label>
                <input
                  type="number"
                  value={thresholds.moderate}
                  onChange={(e) => setThresholds({ ...thresholds, moderate: Number(e.target.value) })}
                  className="input-field"
                />
              </div>
            </div>
          </div>

          <button type="submit" className="btn-primary">
            <Save className="w-4 h-4" /> Save Profile & Preferences
          </button>
        </form>

        <form onSubmit={changePassword} className="card p-6 space-y-4">
          <h2 className="font-semibold text-[#191919] border-b border-gray-100 pb-2">Change Password</h2>
          <div className="grid sm:grid-cols-2 gap-4">
            <input
              type="password"
              required
              placeholder="Current password"
              value={passwords.current_password}
              onChange={(e) => setPasswords({ ...passwords, current_password: e.target.value })}
              className="input-field"
            />
            <input
              type="password"
              required
              minLength={8}
              placeholder="New password (min 8 chars)"
              value={passwords.new_password}
              onChange={(e) => setPasswords({ ...passwords, new_password: e.target.value })}
              className="input-field"
            />
          </div>
          <button type="submit" className="btn-secondary">
            Update Password
          </button>
        </form>
      </div>
    </Layout>
  );
}
