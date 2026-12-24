import { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { CheckCircle2, RefreshCw, Save, UploadCloud, Users } from 'lucide-react';
import { Layout } from '../components/Layout';
import { LoadingSkeleton } from '../components/LoadingSkeleton';
import { apiRequest } from '../services/api';
import { Job } from '../types';

const WEIGHT_LABELS: Record<string, string> = {
  technical_skills: 'Technical Skills Match',
  work_experience: 'Relevant Work Experience',
  education: 'Educational Qualification',
  projects_internships: 'Projects & Internships',
  certifications_additional: 'Certifications & Additional',
  semantic_similarity: 'JD Semantic Similarity',
};

export function JobDetailsPage() {
  const { id } = useParams();
  const [job, setJob] = useState<Job | null>(null);
  const [loading, setLoading] = useState(true);
  const [weights, setWeights] = useState<Record<string, number>>({});
  const [reqSkills, setReqSkills] = useState('');
  const [prefSkills, setPrefSkills] = useState('');
  const [saving, setSaving] = useState(false);
  const [msg, setMsg] = useState('');

  const loadJob = async () => {
    setLoading(true);
    try {
      const data = await apiRequest<Job>(`/api/jobs/${id}`);
      setJob(data);
      setWeights(data.scoring_weights || {});
      setReqSkills((data.required_skills || []).join(', '));
      setPrefSkills((data.preferred_skills || []).join(', '));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadJob();
  }, [id]);

  const handleSave = async () => {
    if (!job) return;
    setSaving(true);
    setMsg('');
    try {
      const updated = await apiRequest<Job>(`/api/jobs/${job.id}`, {
        method: 'PUT',
        body: JSON.stringify({
          required_skills: reqSkills.split(',').map((s) => s.trim()).filter(Boolean),
          preferred_skills: prefSkills.split(',').map((s) => s.trim()).filter(Boolean),
          scoring_weights: weights,
        }),
      });
      setJob(updated);
      setMsg('Saved requirements & weights. Existing candidates were automatically re-scored.');
    } finally {
      setSaving(false);
    }
  };

  const handleRescore = async () => {
    if (!job) return;
    setSaving(true);
    setMsg('');
    try {
      const res = await apiRequest<{ message: string }>(`/api/jobs/${job.id}/rescore`, { method: 'POST' });
      setMsg(res.message);
      loadJob();
    } finally {
      setSaving(false);
    }
  };

  const totalWeight = Object.values(weights).reduce((a, b) => a + Number(b || 0), 0);

  if (loading || !job) {
    return (
      <Layout>
        <LoadingSkeleton rows={6} />
      </Layout>
    );
  }

  return (
    <Layout>
      <div className="space-y-5">
        <div className="card p-6">
          <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
            <div>
              <div className="flex items-center gap-2">
                <h1 className="text-2xl font-bold text-[#191919]">{job.title}</h1>
                <span
                  className={`px-2.5 py-0.5 rounded-full text-xs font-medium ${
                    job.is_active
                      ? 'bg-emerald-50 text-emerald-700 border border-emerald-200'
                      : 'bg-gray-100 text-gray-600'
                  }`}
                >
                  {job.is_active ? 'Active' : 'Inactive'}
                </span>
              </div>
              <p className="text-sm text-gray-600 mt-1">
                {job.company_name} · {job.location || 'Location unspecified'} · {job.employment_type} · Min{' '}
                {job.min_experience_years} yrs · {job.min_education || 'Education flexible'}
              </p>
            </div>
            <div className="flex flex-wrap gap-2">
              <Link to={`/screen?job_id=${job.id}`} className="btn-primary">
                <UploadCloud className="w-4 h-4" /> Upload Resumes
              </Link>
              <Link to={`/rankings?job_id=${job.id}`} className="btn-secondary">
                <Users className="w-4 h-4" /> Candidate Rankings ({job.screened_count})
              </Link>
            </div>
          </div>

          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 mt-5 pt-4 border-t border-gray-100">
            <div className="bg-[#F8FAFC] p-3 rounded-lg">
              <p className="text-xs text-gray-500">Uploaded</p>
              <p className="text-lg font-bold">{job.resume_count}</p>
            </div>
            <div className="bg-[#F8FAFC] p-3 rounded-lg">
              <p className="text-xs text-gray-500">Screened</p>
              <p className="text-lg font-bold">{job.screened_count}</p>
            </div>
            <div className="bg-[#F8FAFC] p-3 rounded-lg">
              <p className="text-xs text-gray-500">Shortlisted</p>
              <p className="text-lg font-bold text-emerald-700">{job.shortlisted_count}</p>
            </div>
            <div className="bg-[#F8FAFC] p-3 rounded-lg">
              <p className="text-xs text-gray-500">Avg Match Score</p>
              <p className="text-lg font-bold text-[#0A66C2]">{job.avg_score}%</p>
            </div>
          </div>
        </div>

        {msg && (
          <div className="p-3 rounded-lg bg-emerald-50 border border-emerald-200 text-emerald-700 text-sm flex items-center gap-2">
            <CheckCircle2 className="w-4 h-4 shrink-0" />
            {msg}
          </div>
        )}

        <div className="grid lg:grid-cols-12 gap-5">
          <div className="lg:col-span-7 space-y-4">
            <div className="card p-6 space-y-4">
              <h2 className="font-semibold text-[#191919]">Job Description</h2>
              <p className="text-sm text-gray-700 whitespace-pre-line leading-relaxed">{job.description}</p>
              {job.responsibilities && (
                <>
                  <h3 className="font-semibold text-sm text-[#191919] pt-2">Responsibilities</h3>
                  <p className="text-sm text-gray-700 whitespace-pre-line">{job.responsibilities}</p>
                </>
              )}
            </div>

            <div className="card p-6 space-y-4">
              <h2 className="font-semibold text-[#191919]">Editable Skill Requirements</h2>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Required skills</label>
                <input
                  value={reqSkills}
                  onChange={(e) => setReqSkills(e.target.value)}
                  className="input-field"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Preferred skills</label>
                <input
                  value={prefSkills}
                  onChange={(e) => setPrefSkills(e.target.value)}
                  className="input-field"
                />
              </div>
              <div className="flex flex-wrap gap-2">
                <button onClick={handleSave} disabled={saving} className="btn-primary">
                  <Save className="w-4 h-4" /> {saving ? 'Saving...' : 'Save & Re-Score'}
                </button>
                <button onClick={handleRescore} disabled={saving} className="btn-secondary">
                  <RefreshCw className="w-4 h-4" /> Re-Score Candidates
                </button>
              </div>
            </div>
          </div>

          <div className="lg:col-span-5">
            <div className="card p-6 space-y-4">
              <div className="flex items-center justify-between">
                <h2 className="font-semibold text-[#191919]">Configurable Scoring Weights</h2>
                <span className="text-xs font-semibold text-[#0A66C2]">Total: {totalWeight}%</span>
              </div>
              <p className="text-xs text-gray-500">
                Adjust how much each category contributes to the candidate matching score.
              </p>
              <div className="space-y-3">
                {Object.keys(WEIGHT_LABELS).map((key) => (
                  <div key={key}>
                    <div className="flex justify-between text-xs font-medium text-gray-700 mb-1">
                      <span>{WEIGHT_LABELS[key]}</span>
                      <span>{weights[key] ?? 0}%</span>
                    </div>
                    <input
                      type="range"
                      min={0}
                      max={60}
                      step={5}
                      value={weights[key] ?? 0}
                      onChange={(e) =>
                        setWeights({ ...weights, [key]: Number(e.target.value) })
                      }
                      className="w-full accent-[#0A66C2]"
                    />
                  </div>
                ))}
              </div>
              <button onClick={handleSave} disabled={saving} className="btn-primary w-full">
                Apply Weights & Re-Score
              </button>
            </div>
          </div>
        </div>
      </div>
    </Layout>
  );
}
