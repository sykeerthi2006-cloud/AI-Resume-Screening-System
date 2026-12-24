import { useEffect, useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { GitCompare, ShieldCheck } from 'lucide-react';
import { EmptyState } from '../components/EmptyState';
import { Layout } from '../components/Layout';
import { CategoryBadge, getScoreColor } from '../components/ScoreBadge';
import { apiRequest } from '../services/api';
import { CandidateRow } from '../types';

export function CandidateComparisonPage() {
  const [params] = useSearchParams();
  const [allCandidates, setAllCandidates] = useState<CandidateRow[]>([]);
  const [selectedIds, setSelectedIds] = useState<number[]>(
    (params.get('ids') || '')
      .split(',')
      .map(Number)
      .filter((n) => !Number.isNaN(n) && n > 0)
  );
  const [compared, setCompared] = useState<any[]>([]);

  useEffect(() => {
    apiRequest<{ items: CandidateRow[] }>('/api/candidates?page_size=100').then((r) => setAllCandidates(r.items));
  }, []);

  useEffect(() => {
    if (selectedIds.length >= 2) {
      apiRequest<{ candidates: any[] }>('/api/candidates/compare', {
        method: 'POST',
        body: JSON.stringify({ candidate_ids: selectedIds.slice(0, 5) }),
      })
        .then((r) => setCompared(r.candidates))
        .catch(() => setCompared([]));
    } else {
      setCompared([]);
    }
  }, [selectedIds]);

  const toggle = (id: number) => {
    setSelectedIds((prev) =>
      prev.includes(id) ? prev.filter((x) => x !== id) : prev.length < 5 ? [...prev, id] : prev
    );
  };

  return (
    <Layout>
      <div className="space-y-5">
        <div>
          <h1 className="text-2xl font-bold text-[#191919]">Side-by-Side Candidate Comparison</h1>
          <p className="text-sm text-gray-600">
            Select 2 to 5 candidates to compare scores, skills, mandatory coverage, experience, and education.
          </p>
        </div>

        {/* Selector pills */}
        <div className="card p-4">
          <p className="text-xs font-semibold text-gray-500 uppercase mb-2">
            Select Candidates ({selectedIds.length}/5 selected)
          </p>
          <div className="flex flex-wrap gap-2 max-h-40 overflow-y-auto">
            {allCandidates.map((c) => {
              const active = selectedIds.includes(c.id);
              return (
                <button
                  key={c.id}
                  onClick={() => toggle(c.id)}
                  className={`px-3 py-1.5 rounded-full text-xs font-medium border cursor-pointer transition ${
                    active
                      ? 'bg-[#0A66C2] text-white border-[#0A66C2]'
                      : 'bg-white text-gray-700 border-gray-300 hover:border-[#0A66C2]'
                  }`}
                >
                  {c.full_name} ({c.overall_score}%)
                </button>
              );
            })}
          </div>
        </div>

        {compared.length < 2 ? (
          <EmptyState
            icon={GitCompare}
            title="Select at least 2 candidates to compare"
            description="Choose up to 5 candidates above or check candidates in the ranking table to view a side-by-side breakdown."
          />
        ) : (
          <>
            <div className="card overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="bg-[#F8FAFC] border-b border-gray-200">
                    <th className="p-3 text-left text-xs uppercase text-gray-500 w-44">Criteria</th>
                    {compared.map((c) => (
                      <th key={c.id} className="p-3 text-left min-w-[180px]">
                        <Link to={`/candidates/${c.id}`} className="font-bold text-[#0A66C2] hover:underline">
                          {c.full_name}
                        </Link>
                        <p className="text-xs font-normal text-gray-500">{c.job_title}</p>
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-100">
                  <tr>
                    <td className="p-3 font-medium text-gray-700">Overall Score</td>
                    {compared.map((c) => (
                      <td key={c.id} className="p-3">
                        <p className={`text-xl font-bold ${getScoreColor(c.overall_score)}`}>{c.overall_score}%</p>
                        <CategoryBadge category={c.category} />
                      </td>
                    ))}
                  </tr>
                  <tr>
                    <td className="p-3 font-medium text-gray-700">Mandatory Coverage</td>
                    {compared.map((c) => (
                      <td key={c.id} className="p-3 font-semibold">
                        {c.mandatory_coverage != null ? `${c.mandatory_coverage}%` : 'N/A'}
                      </td>
                    ))}
                  </tr>
                  <tr>
                    <td className="p-3 font-medium text-gray-700">Technical Skills Score</td>
                    {compared.map((c) => (
                      <td key={c.id} className="p-3 font-semibold">{c.technical_skills_score}%</td>
                    ))}
                  </tr>
                  <tr>
                    <td className="p-3 font-medium text-gray-700">Experience</td>
                    {compared.map((c) => (
                      <td key={c.id} className="p-3">
                        {c.total_experience_years} yrs <span className="text-xs text-gray-500">({c.experience_score}%)</span>
                      </td>
                    ))}
                  </tr>
                  <tr>
                    <td className="p-3 font-medium text-gray-700">Education</td>
                    {compared.map((c) => (
                      <td key={c.id} className="p-3 text-xs">{c.education_summary || 'Unavailable'}</td>
                    ))}
                  </tr>
                  <tr>
                    <td className="p-3 font-medium text-gray-700">Projects / Internships</td>
                    {compared.map((c) => (
                      <td key={c.id} className="p-3 text-xs">
                        {c.projects_count} project(s) · {c.internships_count} internship(s)
                      </td>
                    ))}
                  </tr>
                  <tr>
                    <td className="p-3 font-medium text-gray-700">Certifications</td>
                    {compared.map((c) => (
                      <td key={c.id} className="p-3 text-xs">{c.certifications_count} cert(s)</td>
                    ))}
                  </tr>
                  <tr>
                    <td className="p-3 font-medium text-gray-700">Matched Skills</td>
                    {compared.map((c) => (
                      <td key={c.id} className="p-3">
                        <div className="flex flex-wrap gap-1">
                          {(c.matched_skills || []).map((s: string) => (
                            <span key={s} className="px-2 py-0.5 rounded bg-emerald-50 text-emerald-700 text-[11px]">
                              {s}
                            </span>
                          ))}
                        </div>
                      </td>
                    ))}
                  </tr>
                  <tr>
                    <td className="p-3 font-medium text-gray-700">Missing Required Skills</td>
                    {compared.map((c) => (
                      <td key={c.id} className="p-3">
                        <div className="flex flex-wrap gap-1">
                          {(c.missing_required_skills || []).map((s: string) => (
                            <span key={s} className="px-2 py-0.5 rounded bg-rose-50 text-rose-700 text-[11px]">
                              {s}
                            </span>
                          ))}
                          {!(c.missing_required_skills || []).length && (
                            <span className="text-xs text-emerald-600">None</span>
                          )}
                        </div>
                      </td>
                    ))}
                  </tr>
                </tbody>
              </table>
            </div>

            <div className="p-3 rounded-lg bg-amber-50 border border-amber-200 text-xs text-amber-800 flex items-center gap-2">
              <ShieldCheck className="w-4 h-4 shrink-0" />
              This comparison does not automatically declare a winner. Authorized human recruiters must make the final hiring decision.
            </div>
          </>
        )}
      </div>
    </Layout>
  );
}
