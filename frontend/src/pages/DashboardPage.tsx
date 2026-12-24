import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  ArrowRight,
  BookmarkCheck,
  Briefcase,
  Building2,
  CheckCircle2,
  Clock,
  FileBarChart2,
  FileUp,
  Plus,
  Sparkles,
  TrendingUp,
  Users,
  XCircle,
} from 'lucide-react';
import { Layout } from '../components/Layout';
import { CategoryBadge, getScoreColor } from '../components/ScoreBadge';
import { useAuth } from '../context/AuthContext';
import { apiRequest } from '../services/api';

interface DashboardData {
  stats: {
    total_jobs: number;
    active_jobs: number;
    total_resumes: number;
    candidates_screened: number;
    candidates_shortlisted: number;
    avg_matching_score: number;
    pending_reviews: number;
  };
  top_jobs: any[];
  recent_shortlisted: any[];
  recommendations: any[];
  recent_activity: any[];
}

export function DashboardPage() {
  const { user } = useAuth();
  const [data, setData] = useState<DashboardData | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    apiRequest<DashboardData>('/api/analytics/dashboard')
      .then(setData)
      .finally(() => setLoading(false));
  }, []);

  const initials = (user?.full_name || 'R')
    .split(' ')
    .map((p) => p[0])
    .join('')
    .slice(0, 2)
    .toUpperCase();

  const stats = data?.stats;

  return (
    <Layout>
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-5 items-start">
        {/* LEFT SIDEBAR: LinkedIn-style Recruiter Profile Card */}
        <aside className="lg:col-span-3 space-y-4">
          <div className="card overflow-hidden">
            <div className="h-16 bg-gradient-to-r from-[#0A66C2] via-[#0073B1] to-[#378FE9]" />
            <div className="px-4 pb-4">
              <div className="-mt-9 mb-2 flex justify-center">
                <div className="w-16 h-16 rounded-full bg-[#0A66C2] border-2 border-white text-white text-xl font-bold flex items-center justify-center shadow">
                  {initials}
                </div>
              </div>
              <div className="text-center border-b border-gray-100 pb-3">
                <Link to="/settings" className="font-semibold text-[#191919] hover:underline">
                  {user?.full_name}
                </Link>
                <p className="text-xs text-gray-500 mt-0.5">{user?.title || 'Recruiter'}</p>
                {user?.company_name && (
                  <p className="text-xs text-[#0A66C2] font-medium mt-1 flex items-center justify-center gap-1">
                    <Building2 className="w-3.5 h-3.5" /> {user.company_name}
                  </p>
                )}
              </div>

              <div className="pt-3 space-y-2 text-xs">
                <Link
                  to="/jobs"
                  className="flex items-center justify-between text-gray-600 hover:bg-gray-50 p-1.5 rounded"
                >
                  <span>Active job openings</span>
                  <span className="font-bold text-[#0A66C2]">{stats?.active_jobs ?? 0}</span>
                </Link>
                <Link
                  to="/shortlisted"
                  className="flex items-center justify-between text-gray-600 hover:bg-gray-50 p-1.5 rounded"
                >
                  <span>Saved / Shortlisted</span>
                  <span className="font-bold text-emerald-700">{stats?.candidates_shortlisted ?? 0}</span>
                </Link>
                <Link
                  to="/rankings?status=manual_review"
                  className="flex items-center justify-between text-gray-600 hover:bg-gray-50 p-1.5 rounded"
                >
                  <span>Pending reviews</span>
                  <span className="font-bold text-amber-600">{stats?.pending_reviews ?? 0}</span>
                </Link>
              </div>
            </div>
          </div>

          {/* Quick Navigation */}
          <div className="card p-4 space-y-1.5">
            <h3 className="text-xs font-semibold text-gray-500 uppercase tracking-wider mb-2">
              Quick Workspace
            </h3>
            {[
              { to: '/jobs/create', label: 'Post a New Job', icon: Plus },
              { to: '/screen', label: 'Batch Upload Resumes', icon: FileUp },
              { to: '/processing', label: 'Processing Queue', icon: Clock },
              { to: '/shortlisted', label: 'Shortlisted Candidates', icon: BookmarkCheck },
              { to: '/reports', label: 'Download Reports', icon: FileBarChart2 },
            ].map((item) => (
              <Link
                key={item.to}
                to={item.to}
                className="flex items-center gap-2.5 px-2.5 py-2 rounded-lg text-sm text-gray-700 hover:bg-[#EEF3F8] hover:text-[#0A66C2] transition"
              >
                <item.icon className="w-4 h-4 text-[#0A66C2]" />
                <span>{item.label}</span>
              </Link>
            ))}
          </div>
        </aside>

        {/* CENTER SECTION: Main Recruiter Feed & Workspace */}
        <section className="lg:col-span-6 space-y-4">
          {/* Welcome + Action Box */}
          <div className="card p-5">
            <div className="flex items-start justify-between gap-3">
              <div>
                <h1 className="text-xl font-bold text-[#191919]">
                  Welcome back, {user?.full_name?.split(' ')[0]}
                </h1>
                <p className="text-sm text-gray-600 mt-0.5">
                  Manage open roles, screen resumes with NLP matching, and review top-ranked candidates.
                </p>
              </div>
            </div>
            <div className="flex flex-wrap gap-2.5 mt-4 pt-3 border-t border-gray-100">
              <Link to="/jobs/create" className="btn-primary">
                <Plus className="w-4 h-4" /> Create Job
              </Link>
              <Link to="/screen" className="btn-secondary">
                <FileUp className="w-4 h-4" /> Upload Resumes
              </Link>
              <Link to="/rankings" className="btn-ghost border border-gray-200 rounded-full px-4">
                <Users className="w-4 h-4" /> View Rankings
              </Link>
            </div>
          </div>

          {/* 6 Real DB-backed KPI cards */}
          <div className="grid grid-cols-2 sm:grid-cols-3 gap-3">
            {[
              { label: 'Total Jobs Posted', value: stats?.total_jobs ?? 0, icon: Briefcase, color: 'text-[#0A66C2]' },
              { label: 'Resumes Uploaded', value: stats?.total_resumes ?? 0, icon: FileUp, color: 'text-indigo-600' },
              { label: 'Candidates Screened', value: stats?.candidates_screened ?? 0, icon: Users, color: 'text-sky-600' },
              { label: 'Shortlisted', value: stats?.candidates_shortlisted ?? 0, icon: BookmarkCheck, color: 'text-emerald-600' },
              {
                label: 'Avg Matching Score',
                value: `${stats?.avg_matching_score ?? 0}%`,
                icon: TrendingUp,
                color: 'text-[#0A66C2]',
              },
              { label: 'Pending Reviews', value: stats?.pending_reviews ?? 0, icon: Clock, color: 'text-amber-600' },
            ].map((k) => (
              <div key={k.label} className="card p-3.5">
                <div className="flex items-center justify-between mb-1">
                  <span className="text-xs text-gray-500 font-medium">{k.label}</span>
                  <k.icon className={`w-4 h-4 ${k.color}`} />
                </div>
                <p className="text-xl font-bold text-[#191919]">{loading ? '—' : k.value}</p>
              </div>
            ))}
          </div>

          {/* Candidate Recommendations */}
          <div className="card p-5">
            <div className="flex items-center justify-between mb-3">
              <div className="flex items-center gap-2">
                <Sparkles className="w-4 h-4 text-[#0A66C2]" />
                <h2 className="font-semibold text-[#191919]">Top Candidate Recommendations</h2>
              </div>
              <Link to="/rankings" className="text-xs font-semibold text-[#0A66C2] hover:underline flex items-center gap-1">
                See all <ArrowRight className="w-3.5 h-3.5" />
              </Link>
            </div>

            {loading ? (
              <div className="space-y-3 animate-pulse">
                <div className="h-16 bg-gray-100 rounded-lg" />
                <div className="h-16 bg-gray-100 rounded-lg" />
              </div>
            ) : !data?.recommendations.length ? (
              <div className="text-center py-6 bg-gray-50 rounded-lg border border-dashed border-gray-200">
                <p className="text-sm text-gray-600">No screened candidates yet.</p>
                <p className="text-xs text-gray-500 mt-1">
                  Create a job opening and upload PDF, DOCX, or TXT resumes to see AI-ranked recommendations.
                </p>
              </div>
            ) : (
              <div className="divide-y divide-gray-100">
                {data.recommendations.map((c) => (
                  <Link
                    key={c.id}
                    to={`/candidates/${c.id}`}
                    className="flex items-start justify-between gap-3 py-3 hover:bg-gray-50 -mx-2 px-2 rounded-lg transition"
                  >
                    <div className="min-w-0">
                      <p className="font-semibold text-sm text-[#191919] hover:text-[#0A66C2]">
                        {c.full_name}
                      </p>
                      <p className="text-xs text-gray-500 truncate">
                        {c.headline} · <span className="text-gray-700 font-medium">{c.job_title}</span>
                      </p>
                      <div className="flex flex-wrap gap-1 mt-1.5">
                        {c.matched_skills.slice(0, 4).map((s: string) => (
                          <span
                            key={s}
                            className="px-2 py-0.5 rounded bg-[#E8F3FF] text-[#0A66C2] text-[11px] font-medium"
                          >
                            {s}
                          </span>
                        ))}
                      </div>
                    </div>
                    <div className="text-right shrink-0">
                      <p className={`text-base font-bold ${getScoreColor(c.overall_score)}`}>
                        {c.overall_score}%
                      </p>
                      <CategoryBadge category={c.category} />
                    </div>
                  </Link>
                ))}
              </div>
            )}
          </div>

          {/* Recent Screening Activity */}
          <div className="card p-5">
            <div className="flex items-center justify-between mb-3">
              <h2 className="font-semibold text-[#191919]">Recent Screening Activity</h2>
              <Link to="/processing" className="text-xs font-semibold text-[#0A66C2] hover:underline">
                View queue
              </Link>
            </div>
            {!data?.recent_activity.length ? (
              <p className="text-sm text-gray-500">No resumes uploaded yet.</p>
            ) : (
              <div className="space-y-2.5">
                {data.recent_activity.map((act) => (
                  <div
                    key={act.id}
                    className="flex items-center justify-between text-sm py-2 px-3 rounded-lg bg-[#F8FAFC] border border-gray-100"
                  >
                    <div className="flex items-center gap-2.5 min-w-0">
                      {act.status === 'processed' ? (
                        <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0" />
                      ) : act.status === 'failed' ? (
                        <XCircle className="w-4 h-4 text-red-500 shrink-0" />
                      ) : (
                        <Clock className="w-4 h-4 text-amber-500 shrink-0" />
                      )}
                      <div className="min-w-0">
                        <p className="font-medium text-gray-800 truncate">{act.filename}</p>
                        <p className="text-xs text-gray-500 truncate">{act.job_title}</p>
                      </div>
                    </div>
                    <span className="text-xs font-medium capitalize text-gray-600 shrink-0">{act.status}</span>
                  </div>
                ))}
              </div>
            )}
          </div>
        </section>

        {/* RIGHT SIDEBAR: Top Jobs, Shortlisted, Insights */}
        <aside className="lg:col-span-3 space-y-4">
          <div className="card p-4">
            <div className="flex items-center justify-between mb-3">
              <h3 className="font-semibold text-sm text-[#191919]">Top Job Openings</h3>
              <Link to="/jobs" className="text-xs text-[#0A66C2] hover:underline font-medium">
                All
              </Link>
            </div>
            {!data?.top_jobs.length ? (
              <p className="text-xs text-gray-500">No jobs created yet.</p>
            ) : (
              <div className="space-y-3">
                {data.top_jobs.map((j) => (
                  <Link key={j.id} to={`/jobs/${j.id}`} className="block hover:bg-gray-50 -mx-2 px-2 py-1.5 rounded">
                    <p className="text-sm font-semibold text-[#191919] truncate">{j.title}</p>
                    <p className="text-xs text-gray-500 truncate">
                      {j.company_name} {j.location ? `· ${j.location}` : ''}
                    </p>
                    <div className="flex items-center justify-between text-[11px] text-gray-600 mt-1">
                      <span>{j.screened_count} screened</span>
                      <span className="font-semibold text-[#0A66C2]">{j.avg_score}% avg</span>
                    </div>
                  </Link>
                ))}
              </div>
            )}
          </div>

          <div className="card p-4">
            <h3 className="font-semibold text-sm text-[#191919] mb-3">Recently Shortlisted</h3>
            {!data?.recent_shortlisted.length ? (
              <p className="text-xs text-gray-500">Shortlist strong matches to keep them here.</p>
            ) : (
              <div className="space-y-2.5">
                {data.recent_shortlisted.map((c) => (
                  <Link key={c.id} to={`/candidates/${c.id}`} className="flex items-center justify-between gap-2 hover:bg-gray-50 p-1 rounded">
                    <div className="min-w-0">
                      <p className="text-sm font-medium text-[#191919] truncate">{c.full_name}</p>
                      <p className="text-[11px] text-gray-500 truncate">{c.job_title}</p>
                    </div>
                    <span className="text-xs font-bold text-emerald-700 shrink-0">{c.overall_score}%</span>
                  </Link>
                ))}
              </div>
            )}
          </div>

          <div className="card p-4 bg-[#F8FAFC]">
            <h3 className="font-semibold text-sm text-[#191919] mb-1.5">Responsible AI Notice</h3>
            <p className="text-xs text-gray-600 leading-relaxed">
              Matching scores exclude candidate names, emails, location, and protected characteristics.
              Always review extracted evidence before making hiring decisions.
            </p>
          </div>
        </aside>
      </div>
    </Layout>
  );
}
