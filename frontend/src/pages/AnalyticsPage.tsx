import { useEffect, useState } from 'react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { Layout } from '../components/Layout';
import { LoadingSkeleton } from '../components/LoadingSkeleton';
import { apiRequest } from '../services/api';
import { Job } from '../types';

const COLORS = ['#059669', '#0A66C2', '#D97706', '#E11D48', '#7C3AED'];

export function AnalyticsPage() {
  const [jobs, setJobs] = useState<Job[]>([]);
  const [jobId, setJobId] = useState('');
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    apiRequest<Job[]>('/api/jobs').then(setJobs);
  }, []);

  useEffect(() => {
    setLoading(true);
    const q = jobId ? `?job_id=${jobId}` : '';
    apiRequest(`/api/analytics/overview${q}`)
      .then(setData)
      .finally(() => setLoading(false));
  }, [jobId]);

  const s = data?.summary || {};

  return (
    <Layout>
      <div className="space-y-5">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <div>
            <h1 className="text-2xl font-bold text-[#191919]">Screening Analytics</h1>
            <p className="text-sm text-gray-600">
              Real-time metrics calculated from your screened candidates and database records.
            </p>
          </div>
          <select
            value={jobId}
            onChange={(e) => setJobId(e.target.value)}
            className="input-field max-w-xs"
          >
            <option value="">All Job Openings</option>
            {jobs.map((j) => (
              <option key={j.id} value={j.id}>
                {j.title}
              </option>
            ))}
          </select>
        </div>

        {loading || !data ? (
          <LoadingSkeleton rows={6} />
        ) : (
          <>
            <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3">
              {[
                { label: 'Jobs Posted', val: s.total_jobs },
                { label: 'Resumes Processed', val: s.total_resumes },
                { label: 'Screened', val: s.candidates_screened },
                { label: 'Shortlisted', val: s.candidates_shortlisted },
                { label: 'Avg Match Score', val: `${s.avg_matching_score}%` },
                { label: 'Success Rate', val: `${s.processing_success_rate}%` },
              ].map((k) => (
                <div key={k.label} className="card p-4">
                  <p className="text-xs text-gray-500">{k.label}</p>
                  <p className="text-xl font-bold text-[#0A66C2] mt-1">{k.val}</p>
                </div>
              ))}
            </div>

            <div className="grid lg:grid-cols-2 gap-5">
              {/* Match Category Distribution */}
              <div className="card p-5">
                <h2 className="font-semibold text-sm text-[#191919] mb-4">Candidate Score Distribution</h2>
                <div className="h-64">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={data.category_distribution}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#E5E7EB" />
                      <XAxis dataKey="name" tick={{ fontSize: 10 }} interval={0} angle={-10} height={50} />
                      <YAxis allowDecimals={false} tick={{ fontSize: 11 }} />
                      <Tooltip />
                      <Bar dataKey="value" fill="#0A66C2" radius={[4, 4, 0, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>

              {/* Processing Success & Failure Rates */}
              <div className="card p-5">
                <h2 className="font-semibold text-sm text-[#191919] mb-4">Processing Status Breakdown</h2>
                <div className="h-64">
                  <ResponsiveContainer width="100%" height="100%">
                    <PieChart>
                      <Pie
                        data={data.processing_rates.filter((d: any) => d.value > 0)}
                        dataKey="value"
                        nameKey="name"
                        cx="50%"
                        cy="50%"
                        outerRadius={80}
                        label
                      >
                        {data.processing_rates.map((_: any, i: number) => (
                          <Cell key={i} fill={COLORS[i % COLORS.length]} />
                        ))}
                      </Pie>
                      <Tooltip />
                      <Legend />
                    </PieChart>
                  </ResponsiveContainer>
                </div>
              </div>

              {/* Top Skills Distribution */}
              <div className="card p-5">
                <h2 className="font-semibold text-sm text-[#191919] mb-4">Top Extracted Skills</h2>
                <div className="h-64">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={data.skill_distribution} layout="vertical" margin={{ left: 20 }}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#E5E7EB" />
                      <XAxis type="number" allowDecimals={false} tick={{ fontSize: 11 }} />
                      <YAxis dataKey="name" type="category" width={100} tick={{ fontSize: 11 }} />
                      <Tooltip />
                      <Bar dataKey="count" fill="#059669" radius={[0, 4, 4, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>

              {/* Experience Distribution */}
              <div className="card p-5">
                <h2 className="font-semibold text-sm text-[#191919] mb-4">Candidate Experience Distribution</h2>
                <div className="h-64">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={data.experience_distribution}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#E5E7EB" />
                      <XAxis dataKey="range" tick={{ fontSize: 11 }} />
                      <YAxis allowDecimals={false} tick={{ fontSize: 11 }} />
                      <Tooltip />
                      <Bar dataKey="count" fill="#4F46E5" radius={[4, 4, 0, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>

              {/* Education Distribution */}
              <div className="card p-5">
                <h2 className="font-semibold text-sm text-[#191919] mb-4">Education Distribution</h2>
                <div className="h-64">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={data.education_distribution}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#E5E7EB" />
                      <XAxis dataKey="name" tick={{ fontSize: 11 }} />
                      <YAxis allowDecimals={false} tick={{ fontSize: 11 }} />
                      <Tooltip />
                      <Bar dataKey="count" fill="#0284C7" radius={[4, 4, 0, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>

              {/* Shortlisting Status Distribution */}
              <div className="card p-5">
                <h2 className="font-semibold text-sm text-[#191919] mb-4">Recruiter Pipeline Status</h2>
                <div className="h-64">
                  <ResponsiveContainer width="100%" height="100%">
                    <PieChart>
                      <Pie
                        data={data.status_distribution.filter((d: any) => d.value > 0)}
                        dataKey="value"
                        nameKey="name"
                        cx="50%"
                        cy="50%"
                        innerRadius={45}
                        outerRadius={80}
                        label
                      >
                        {data.status_distribution.map((_: any, i: number) => (
                          <Cell key={i} fill={COLORS[i % COLORS.length]} />
                        ))}
                      </Pie>
                      <Tooltip />
                      <Legend />
                    </PieChart>
                  </ResponsiveContainer>
                </div>
              </div>
            </div>
          </>
        )}
      </div>
    </Layout>
  );
}
