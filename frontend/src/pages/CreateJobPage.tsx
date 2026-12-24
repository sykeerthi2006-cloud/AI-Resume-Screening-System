import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { AlertCircle, Sparkles, CheckCircle2 } from 'lucide-react';
import { Layout } from '../components/Layout';
import { useAuth } from '../context/AuthContext';
import { apiRequest } from '../services/api';
import { Job } from '../types';

export function CreateJobPage() {
  const { user } = useAuth();
  const navigate = useNavigate();
  const [form, setForm] = useState({
    title: '',
    company_name: user?.company_name || '',
    department: user?.department || '',
    location: '',
    employment_type: 'Full-time',
    min_experience_years: 0,
    min_education: '',
    required_skills: '',
    preferred_skills: '',
    soft_skills: '',
    certifications: '',
    responsibilities: '',
    description: '',
  });
  const [analyzing, setAnalyzing] = useState(false);
  const [analyzed, setAnalyzed] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');

  const splitList = (s: string) =>
    s
      .split(',')
      .map((x) => x.trim())
      .filter(Boolean);

  const handleAnalyze = async () => {
    if (form.description.trim().length < 15) {
      setError('Enter a job description (at least 15 characters) before analyzing.');
      return;
    }
    setError('');
    setAnalyzing(true);
    try {
      const res = await apiRequest<any>('/api/jobs/analyze', {
        method: 'POST',
        body: JSON.stringify({
          description: form.description,
          required_skills: splitList(form.required_skills),
          preferred_skills: splitList(form.preferred_skills),
          responsibilities: form.responsibilities,
        }),
      });
      setForm((prev) => ({
        ...prev,
        required_skills: (res.required_technical_skills || []).join(', '),
        preferred_skills: (res.preferred_technical_skills || []).join(', '),
        soft_skills: (res.soft_skills || []).join(', '),
        certifications: (res.certifications || []).join(', '),
        min_experience_years: res.min_experience_years ?? prev.min_experience_years,
        min_education:
          prev.min_education ||
          (res.educational_requirements?.length ? res.educational_requirements[0] : ''),
        responsibilities:
          prev.responsibilities || (res.responsibilities?.length ? res.responsibilities.join('\n') : ''),
      }));
      setAnalyzed(true);
    } catch (err: any) {
      setError(err.message || 'Failed to analyze job description.');
    } finally {
      setAnalyzing(false);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setSubmitting(true);
    try {
      const job = await apiRequest<Job>('/api/jobs', {
        method: 'POST',
        body: JSON.stringify({
          title: form.title,
          company_name: form.company_name,
          department: form.department,
          location: form.location,
          employment_type: form.employment_type,
          min_experience_years: Number(form.min_experience_years) || 0,
          min_education: form.min_education,
          required_skills: splitList(form.required_skills),
          preferred_skills: splitList(form.preferred_skills),
          soft_skills: splitList(form.soft_skills),
          certifications: splitList(form.certifications),
          responsibilities: form.responsibilities,
          description: form.description,
        }),
      });
      navigate(`/jobs/${job.id}`);
    } catch (err: any) {
      setError(err.message || 'Could not create job opening.');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <Layout>
      <div className="max-w-4xl mx-auto">
        <div className="mb-5">
          <h1 className="text-2xl font-bold text-[#191919]">Create Job Opening</h1>
          <p className="text-sm text-gray-600">
            Paste your full job description and use AI Auto-Analyze to extract mandatory skills,
            preferred skills, education, and experience requirements for review.
          </p>
        </div>

        {error && (
          <div className="mb-4 p-3 rounded-lg bg-red-50 border border-red-200 text-red-700 text-sm flex items-start gap-2">
            <AlertCircle className="w-4 h-4 shrink-0 mt-0.5" />
            <span>{error}</span>
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-5">
          <div className="card p-6 space-y-4">
            <h2 className="font-semibold text-[#191919] border-b border-gray-100 pb-2">Role Details</h2>
            <div className="grid sm:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Job title *</label>
                <input
                  required
                  value={form.title}
                  onChange={(e) => setForm({ ...form, title: e.target.value })}
                  placeholder="Senior Machine Learning Engineer"
                  className="input-field"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Company name *</label>
                <input
                  required
                  value={form.company_name}
                  onChange={(e) => setForm({ ...form, company_name: e.target.value })}
                  placeholder="Acme Technologies"
                  className="input-field"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Department</label>
                <input
                  value={form.department}
                  onChange={(e) => setForm({ ...form, department: e.target.value })}
                  placeholder="AI & Data Science"
                  className="input-field"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Location</label>
                <input
                  value={form.location}
                  onChange={(e) => setForm({ ...form, location: e.target.value })}
                  placeholder="Bengaluru / Hybrid"
                  className="input-field"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Employment type</label>
                <select
                  value={form.employment_type}
                  onChange={(e) => setForm({ ...form, employment_type: e.target.value })}
                  className="input-field"
                >
                  <option>Full-time</option>
                  <option>Part-time</option>
                  <option>Contract</option>
                  <option>Internship</option>
                  <option>Remote</option>
                </select>
              </div>
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Min exp (yrs)</label>
                  <input
                    type="number"
                    min={0}
                    step="0.5"
                    value={form.min_experience_years}
                    onChange={(e) =>
                      setForm({ ...form, min_experience_years: Number(e.target.value) })
                    }
                    className="input-field"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Min education</label>
                  <input
                    value={form.min_education}
                    onChange={(e) => setForm({ ...form, min_education: e.target.value })}
                    placeholder="Bachelor's"
                    className="input-field"
                  />
                </div>
              </div>
            </div>
          </div>

          <div className="card p-6 space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-2 border-b border-gray-100 pb-2">
              <h2 className="font-semibold text-[#191919]">Complete Job Description</h2>
              <button
                type="button"
                onClick={handleAnalyze}
                disabled={analyzing}
                className="btn-secondary py-1.5 text-xs"
              >
                <Sparkles className="w-3.5 h-3.5" />
                {analyzing ? 'Analyzing JD...' : 'Auto-Analyze Requirements'}
              </button>
            </div>
            <textarea
              required
              rows={7}
              value={form.description}
              onChange={(e) => setForm({ ...form, description: e.target.value })}
              placeholder="Paste the full job description including Required Skills, Preferred Skills, Responsibilities, Experience, and Education..."
              className="input-field"
            />
            {analyzed && (
              <div className="flex items-center gap-2 text-xs text-emerald-700 bg-emerald-50 border border-emerald-200 rounded-md px-3 py-2">
                <CheckCircle2 className="w-4 h-4 shrink-0" />
                Requirements extracted automatically! Please review and edit them below before saving.
              </div>
            )}
          </div>

          <div className="card p-6 space-y-4">
            <h2 className="font-semibold text-[#191919] border-b border-gray-100 pb-2">
              Extracted Requirements (Editable)
            </h2>
            <div className="grid sm:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Required technical skills (comma-separated)
                </label>
                <input
                  value={form.required_skills}
                  onChange={(e) => setForm({ ...form, required_skills: e.target.value })}
                  placeholder="Python, Machine Learning, SQL, FastAPI"
                  className="input-field"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Preferred skills (comma-separated)
                </label>
                <input
                  value={form.preferred_skills}
                  onChange={(e) => setForm({ ...form, preferred_skills: e.target.value })}
                  placeholder="Docker, AWS, PyTorch"
                  className="input-field"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Soft skills (comma-separated)
                </label>
                <input
                  value={form.soft_skills}
                  onChange={(e) => setForm({ ...form, soft_skills: e.target.value })}
                  placeholder="Communication, Leadership"
                  className="input-field"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Certifications (comma-separated)
                </label>
                <input
                  value={form.certifications}
                  onChange={(e) => setForm({ ...form, certifications: e.target.value })}
                  placeholder="AWS Certified"
                  className="input-field"
                />
              </div>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Responsibilities</label>
              <textarea
                rows={3}
                value={form.responsibilities}
                onChange={(e) => setForm({ ...form, responsibilities: e.target.value })}
                placeholder="Key role responsibilities..."
                className="input-field"
              />
            </div>
          </div>

          <div className="flex justify-end gap-3">
            <button type="button" onClick={() => navigate('/jobs')} className="btn-ghost border border-gray-300 rounded-full px-5">
              Cancel
            </button>
            <button type="submit" disabled={submitting} className="btn-primary px-6">
              {submitting ? 'Saving...' : 'Publish Job Opening'}
            </button>
          </div>
        </form>
      </div>
    </Layout>
  );
}
