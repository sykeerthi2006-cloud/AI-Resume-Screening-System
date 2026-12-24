import { useEffect, useState } from 'react';
import { Link, useNavigate, useSearchParams } from 'react-router-dom';
import {
  ArrowUpDown,
  Bookmark,
  BookmarkCheck,
  GitCompare,
  Search,
  Users,
} from 'lucide-react';
import { EmptyState } from '../components/EmptyState';
import { Layout } from '../components/Layout';
import { LoadingSkeleton } from '../components/LoadingSkeleton';
import { CategoryBadge, getScoreColor } from '../components/ScoreBadge';
import { apiRequest } from '../services/api';
import { CandidateRow, Job } from '../types';

export function CandidateRankingPage({
  shortlistedOnly = false,
  title = 'Candidate Ranking & Screening Results',
}: {
  shortlistedOnly?: boolean;
  title?: string;
}) {
  const [params] = useSearchParams();
  const navigate = useNavigate();
  const [jobs, setJobs] = useState<Job[]>([]);
  const [items, setItems] = useState<CandidateRow[]>([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(true);
  const [selectedIds, setSelectedIds] = useState<number[]>([]);

  const [filters, setFilters] = useState({
    job_id: params.get('job_id') || '',
    search: params.get('search') || '',
    category: '',
    status: params.get('status') || '',
    min_score: '',
    min_experience: '',
    skill: '',
    education: '',
    sort_by: 'score',
    sort_order: 'desc',
    page: 1,
  });

  useEffect(() => {
    apiRequest<Job[]>('/api/jobs').then(setJobs);
  }, []);

  const loadCandidates = async () => {
    setLoading(true);
    try {
      const qs = new URLSearchParams();
      if (filters.job_id) qs.set('job_id', filters.job_id);
      if (filters.search) qs.set('search', filters.search);
      if (filters.category) qs.set('category', filters.category);
      if (filters.status) qs.set('status', filters.status);
      if (shortlistedOnly) qs.set('shortlisted_only', 'true');
      if (filters.min_score) qs.set('min_score', filters.min_score);
      if (filters.min_experience) qs.set('min_experience', filters.min_experience);
      if (filters.skill) qs.set('skill', filters.skill);
      if (filters.education) qs.set('education', filters.education);
      qs.set('sort_by', filters.sort_by);
      qs.set('sort_order', filters.sort_order);
      qs.set('page', String(filters.page));
      qs.set('page_size', '25');

      const data = await apiRequest<{ total: number; items: CandidateRow[] }>(`/api/candidates?${qs.toString()}`);
      setItems(data.items);
      setTotal(data.total);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadCandidates();
  }, [filters.job_id, filters.category, filters.status, filters.sort_by, filters.sort_order, filters.page, shortlistedOnly]);

  const toggleShortlist = async (id: number) => {
    await apiRequest(`/api/candidates/${id}/shortlist`, { method: 'POST' });
    loadCandidates();
  };

  const updateStatus = async (id: number, status: string) => {
    await apiRequest(`/api/candidates/${id}/status`, {
      method: 'PUT',
      body: JSON.stringify({ status }),
    });
    loadCandidates();
  };

  const toggleSelect = (id: number) => {
    setSelectedIds((prev) =>
      prev.includes(id) ? prev.filter((x) => x !== id) : prev.length < 5 ? [...prev, id] : prev
    );
  };

  const toggleSort = (field: string) => {
    setFilters((prev) => ({
      ...prev,
      sort_by: field,
      sort_order: prev.sort_by === field && prev.sort_order === 'desc' ? 'asc' : 'desc',
    }));
  };

  return (
    <Layout>
      <div className="space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <div>
            <h1 className="text-2xl font-bold text-[#191919]">{title}</h1>
            <p className="text-sm text-gray-600">
              {total} candidate{total === 1 ? '' : 's'} found · Select 2–5 candidates to compare side by side.
            </p>
          </div>
          {selectedIds.length >= 2 && (
            <button
              onClick={() => navigate(`/compare?ids=${selectedIds.join(',')}`)}
              className="btn-primary"
            >
              <GitCompare className="w-4 h-4" /> Compare Selected ({selectedIds.length})
            </button>
          )}
        </div>

        {/* Filter bar */}
        <div className="card p-4 grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
          <div className="relative">
            <Search className="w-4 h-4 text-gray-400 absolute left-3 top-1/2 -translate-y-1/2" />
            <input
              value={filters.search}
              onChange={(e) => setFilters({ ...filters, search: e.target.value })}
              onKeyDown={(e) => e.key === 'Enter' && loadCandidates()}
              placeholder="Search candidate name..."
              className="input-field pl-9"
            />
          </div>
          <select
            value={filters.job_id}
            onChange={(e) => setFilters({ ...filters, job_id: e.target.value, page: 1 })}
            className="input-field"
          >
            <option value="">All Job Openings</option>
            {jobs.map((j) => (
              <option key={j.id} value={j.id}>
                {j.title}
              </option>
            ))}
          </select>
          <select
            value={filters.category}
            onChange={(e) => setFilters({ ...filters, category: e.target.value, page: 1 })}
            className="input-field"
          >
            <option value="">All Match Categories</option>
            <option>Excellent Match</option>
            <option>Strong Match</option>
            <option>Moderate Match</option>
            <option>Low Match</option>
            <option>Requires Manual Review</option>
          </select>
          <select
            value={filters.status}
            onChange={(e) => setFilters({ ...filters, status: e.target.value, page: 1 })}
            className="input-field"
          >
            <option value="">All Statuses</option>
            <option value="new">New</option>
            <option value="reviewed">Reviewed</option>
            <option value="shortlisted">Shortlisted</option>
            <option value="manual_review">Manual Review</option>
            <option value="archived">Archived</option>
          </select>
          <input
            value={filters.skill}
            onChange={(e) => setFilters({ ...filters, skill: e.target.value })}
            onKeyDown={(e) => e.key === 'Enter' && loadCandidates()}
            placeholder="Filter by skill (e.g. Python)"
            className="input-field"
          />
          <input
            value={filters.education}
            onChange={(e) => setFilters({ ...filters, education: e.target.value })}
            onKeyDown={(e) => e.key === 'Enter' && loadCandidates()}
            placeholder="Filter by education (e.g. Master)"
            className="input-field"
          />
          <input
            type="number"
            value={filters.min_score}
            onChange={(e) => setFilters({ ...filters, min_score: e.target.value })}
            placeholder="Min score (0-100)"
            className="input-field"
          />
          <div className="flex gap-2">
            <input
              type="number"
              value={filters.min_experience}
              onChange={(e) => setFilters({ ...filters, min_experience: e.target.value })}
              placeholder="Min exp (yrs)"
              className="input-field"
            />
            <button onClick={loadCandidates} className="btn-secondary shrink-0">
              Apply
            </button>
          </div>
        </div>

        {/* Dynamic Ranking Table */}
        {loading ? (
          <LoadingSkeleton rows={6} />
        ) : items.length === 0 ? (
          <EmptyState
            icon={Users}
            title={shortlistedOnly ? 'No shortlisted candidates yet' : 'No matching candidates found'}
            description={
              shortlistedOnly
                ? 'Bookmark candidates from the ranking table or their profile pages to build your shortlist.'
                : 'Upload resumes for a job opening or adjust your filter criteria.'
            }
            action={
              <Link to="/screen" className="btn-primary">
                Upload Resumes
              </Link>
            }
          />
        ) : (
          <div className="card overflow-hidden">
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead className="bg-[#F8FAFC] border-b border-gray-200 text-xs uppercase text-gray-600">
                  <tr>
                    <th className="p-3 w-10">Cmp</th>
                    <th className="p-3 text-left">Rank</th>
                    <th className="p-3 text-left">
                      <button
                        onClick={() => toggleSort('name')}
                        className="inline-flex items-center gap-1 cursor-pointer hover:text-[#191919]"
                      >
                        Candidate <ArrowUpDown className="w-3 h-3" />
                      </button>
                    </th>
                    <th className="p-3 text-left">
                      <button
                        onClick={() => toggleSort('score')}
                        className="inline-flex items-center gap-1 cursor-pointer hover:text-[#191919]"
                      >
                        Score <ArrowUpDown className="w-3 h-3" />
                      </button>
                    </th>
                    <th className="p-3 text-left">
                      <button
                        onClick={() => toggleSort('experience')}
                        className="inline-flex items-center gap-1 cursor-pointer hover:text-[#191919]"
                      >
                        Exp <ArrowUpDown className="w-3 h-3" />
                      </button>
                    </th>
                    <th className="p-3 text-left">Matched Skills</th>
                    <th className="p-3 text-left">Missing Skills</th>
                    <th className="p-3 text-left">Status</th>
                    <th className="p-3 text-right">Save</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-100">
                  {items.map((c) => (
                    <tr key={c.id} className="hover:bg-[#F8FAFC] transition">
                      <td className="p-3 text-center">
                        <input
                          type="checkbox"
                          checked={selectedIds.includes(c.id)}
                          onChange={() => toggleSelect(c.id)}
                          className="accent-[#0A66C2] w-4 h-4 cursor-pointer"
                          title="Select to compare (up to 5)"
                        />
                      </td>
                      <td className="p-3 font-bold text-gray-500">#{c.rank ?? '—'}</td>
                      <td className="p-3 min-w-[200px]">
                        <Link
                          to={`/candidates/${c.id}`}
                          className="font-semibold text-[#0A66C2] hover:underline block"
                        >
                          {c.full_name}
                        </Link>
                        <p className="text-xs text-gray-500 truncate max-w-[220px]">
                          {c.headline || c.job_title}
                        </p>
                      </td>
                      <td className="p-3">
                        <p className={`font-bold text-base ${getScoreColor(c.overall_score)}`}>
                          {c.overall_score}%
                        </p>
                        <CategoryBadge category={c.category} />
                      </td>
                      <td className="p-3 whitespace-nowrap text-gray-700 font-medium">
                        {c.total_experience_years} yrs
                      </td>
                      <td className="p-3 max-w-[200px]">
                        <div className="flex flex-wrap gap-1">
                          {c.matched_skills.slice(0, 3).map((s) => (
                            <span
                              key={s}
                              className="px-2 py-0.5 rounded bg-emerald-50 text-emerald-700 text-[11px] font-medium"
                            >
                              {s}
                            </span>
                          ))}
                          {c.matched_skills.length > 3 && (
                            <span className="text-[11px] text-gray-500">+{c.matched_skills.length - 3}</span>
                          )}
                          {!c.matched_skills.length && <span className="text-xs text-gray-400">—</span>}
                        </div>
                      </td>
                      <td className="p-3 max-w-[180px]">
                        <div className="flex flex-wrap gap-1">
                          {c.missing_required_skills.slice(0, 3).map((s) => (
                            <span
                              key={s}
                              className="px-2 py-0.5 rounded bg-rose-50 text-rose-700 text-[11px] font-medium"
                            >
                              {s}
                            </span>
                          ))}
                          {c.missing_required_skills.length > 3 && (
                            <span className="text-[11px] text-gray-500">
                              +{c.missing_required_skills.length - 3}
                            </span>
                          )}
                          {!c.missing_required_skills.length && (
                            <span className="text-xs text-emerald-600">None</span>
                          )}
                        </div>
                      </td>
                      <td className="p-3">
                        <select
                          value={c.status}
                          onChange={(e) => updateStatus(c.id, e.target.value)}
                          className="text-xs border border-gray-200 rounded-md px-2 py-1 bg-white cursor-pointer"
                        >
                          <option value="new">New</option>
                          <option value="reviewed">Reviewed</option>
                          <option value="shortlisted">Shortlisted</option>
                          <option value="manual_review">Manual Review</option>
                          <option value="archived">Archived</option>
                        </select>
                      </td>
                      <td className="p-3 text-right">
                        <button
                          onClick={() => toggleShortlist(c.id)}
                          className="p-1.5 rounded hover:bg-gray-100 cursor-pointer"
                          title={c.is_shortlisted ? 'Remove from shortlist' : 'Shortlist candidate'}
                        >
                          {c.is_shortlisted ? (
                            <BookmarkCheck className="w-5 h-5 text-emerald-600" />
                          ) : (
                            <Bookmark className="w-5 h-5 text-gray-400" />
                          )}
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            {total > 25 && (
              <div className="p-3 border-t border-gray-100 flex items-center justify-between text-xs text-gray-600">
                <span>
                  Page {filters.page} of {Math.ceil(total / 25)}
                </span>
                <div className="flex gap-2">
                  <button
                    disabled={filters.page <= 1}
                    onClick={() => setFilters({ ...filters, page: filters.page - 1 })}
                    className="btn-ghost border border-gray-200 disabled:opacity-40"
                  >
                    Previous
                  </button>
                  <button
                    disabled={filters.page * 25 >= total}
                    onClick={() => setFilters({ ...filters, page: filters.page + 1 })}
                    className="btn-ghost border border-gray-200 disabled:opacity-40"
                  >
                    Next
                  </button>
                </div>
              </div>
            )}
          </div>
        )}
      </div>
    </Layout>
  );
}
