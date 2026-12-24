import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Briefcase, MapPin, Plus, Search, Trash2, UploadCloud, Users } from 'lucide-react';
import { ConfirmDialog } from '../components/ConfirmDialog';
import { EmptyState } from '../components/EmptyState';
import { Layout } from '../components/Layout';
import { LoadingSkeleton } from '../components/LoadingSkeleton';
import { apiRequest } from '../services/api';
import { Job } from '../types';

export function JobsListPage() {
  const [jobs, setJobs] = useState<Job[]>([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState('');
  const [deleteId, setDeleteId] = useState<number | null>(null);

  const loadJobs = async () => {
    setLoading(true);
    try {
      const q = search.trim() ? `?search=${encodeURIComponent(search.trim())}` : '';
      const data = await apiRequest<Job[]>(`/api/jobs${q}`);
      setJobs(data);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadJobs();
  }, []);

  const toggleActive = async (job: Job) => {
    await apiRequest(`/api/jobs/${job.id}`, {
      method: 'PUT',
      body: JSON.stringify({ is_active: !job.is_active }),
    });
    loadJobs();
  };

  const confirmDelete = async () => {
    if (!deleteId) return;
    await apiRequest(`/api/jobs/${deleteId}`, { method: 'DELETE' });
    setDeleteId(null);
    loadJobs();
  };

  return (
    <Layout>
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 mb-5">
        <div>
          <h1 className="text-2xl font-bold text-[#191919]">Job Openings</h1>
          <p className="text-sm text-gray-600">
            Create, manage, and analyze job descriptions for AI-powered screening.
          </p>
        </div>
        <Link to="/jobs/create" className="btn-primary">
          <Plus className="w-4 h-4" /> Create Job Opening
        </Link>
      </div>

      <div className="card p-3 mb-4 flex gap-2">
        <div className="relative flex-1">
          <Search className="w-4 h-4 text-gray-400 absolute left-3 top-1/2 -translate-y-1/2" />
          <input
            type="text"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && loadJobs()}
            placeholder="Search by job title, company, or department..."
            className="input-field pl-9"
          />
        </div>
        <button onClick={loadJobs} className="btn-secondary">
          Search
        </button>
      </div>

      {loading ? (
        <LoadingSkeleton rows={5} />
      ) : jobs.length === 0 ? (
        <EmptyState
          icon={Briefcase}
          title="No job openings yet"
          description="Create your first job opening so our AI can analyze requirements and screen uploaded resumes."
          action={
            <Link to="/jobs/create" className="btn-primary">
              <Plus className="w-4 h-4" /> Create First Job
            </Link>
          }
        />
      ) : (
        <div className="grid gap-4">
          {jobs.map((job) => (
            <div key={job.id} className="card card-hover p-5">
              <div className="flex flex-col md:flex-row md:items-start justify-between gap-4">
                <div className="min-w-0 flex-1">
                  <div className="flex items-center gap-2 flex-wrap">
                    <Link
                      to={`/jobs/${job.id}`}
                      className="text-lg font-semibold text-[#0A66C2] hover:underline"
                    >
                      {job.title}
                    </Link>
                    <span
                      className={`px-2 py-0.5 rounded-full text-xs font-medium ${
                        job.is_active
                          ? 'bg-emerald-50 text-emerald-700 border border-emerald-200'
                          : 'bg-gray-100 text-gray-600 border border-gray-200'
                      }`}
                    >
                      {job.is_active ? 'Active' : 'Inactive'}
                    </span>
                  </div>
                  <p className="text-sm text-gray-700 font-medium mt-0.5">
                    {job.company_name}
                    {job.department ? ` · ${job.department}` : ''}
                    {job.employment_type ? ` · ${job.employment_type}` : ''}
                  </p>
                  <div className="flex flex-wrap items-center gap-4 text-xs text-gray-500 mt-1.5">
                    {job.location && (
                      <span className="flex items-center gap-1">
                        <MapPin className="w-3.5 h-3.5" /> {job.location}
                      </span>
                    )}
                    <span>Min exp: {job.min_experience_years} yrs</span>
                    {job.min_education && <span>Edu: {job.min_education}</span>}
                  </div>
                  {job.required_skills?.length > 0 && (
                    <div className="flex flex-wrap gap-1.5 mt-3">
                      {job.required_skills.slice(0, 8).map((s) => (
                        <span
                          key={s}
                          className="px-2.5 py-0.5 rounded-full bg-[#EEF3F8] text-[#191919] text-xs font-medium"
                        >
                          {s}
                        </span>
                      ))}
                      {job.required_skills.length > 8 && (
                        <span className="text-xs text-gray-500 self-center">
                          +{job.required_skills.length - 8} more
                        </span>
                      )}
                    </div>
                  )}
                </div>

                <div className="flex flex-col items-end gap-3 shrink-0">
                  <div className="flex items-center gap-4 text-center bg-[#F8FAFC] px-4 py-2 rounded-lg border border-gray-100">
                    <div>
                      <p className="text-base font-bold text-[#191919]">{job.resume_count}</p>
                      <p className="text-[11px] text-gray-500">Resumes</p>
                    </div>
                    <div>
                      <p className="text-base font-bold text-[#0A66C2]">{job.avg_score}%</p>
                      <p className="text-[11px] text-gray-500">Avg Score</p>
                    </div>
                    <div>
                      <p className="text-base font-bold text-emerald-700">{job.shortlisted_count}</p>
                      <p className="text-[11px] text-gray-500">Shortlisted</p>
                    </div>
                  </div>
                  <div className="flex flex-wrap items-center gap-2">
                    <Link to={`/screen?job_id=${job.id}`} className="btn-primary py-1.5 text-xs">
                      <UploadCloud className="w-3.5 h-3.5" /> Upload
                    </Link>
                    <Link to={`/rankings?job_id=${job.id}`} className="btn-secondary py-1.5 text-xs">
                      <Users className="w-3.5 h-3.5" /> Rank
                    </Link>
                    <button
                      onClick={() => toggleActive(job)}
                      className="btn-ghost border border-gray-200 rounded-full text-xs px-3 py-1"
                    >
                      {job.is_active ? 'Deactivate' : 'Activate'}
                    </button>
                    <button
                      onClick={() => setDeleteId(job.id)}
                      className="p-1.5 text-gray-400 hover:text-red-600 rounded cursor-pointer"
                      title="Delete job"
                    >
                      <Trash2 className="w-4 h-4" />
                    </button>
                  </div>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      <ConfirmDialog
        open={deleteId !== null}
        title="Delete job opening?"
        message="This will permanently delete this job, its uploaded resumes, and screening results."
        confirmLabel="Delete"
        onConfirm={confirmDelete}
        onCancel={() => setDeleteId(null)}
      />
    </Layout>
  );
}
