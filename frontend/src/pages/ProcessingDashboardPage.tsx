import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { AlertCircle, CheckCircle2, Clock, RefreshCw, Trash2 } from 'lucide-react';
import { Layout } from '../components/Layout';
import { apiRequest } from '../services/api';

export function ProcessingDashboardPage() {
  const [data, setData] = useState<any>({ summary: {}, items: [] });
  const [filter, setFilter] = useState('');

  const load = async () => {
    const q = filter ? `?status=${filter}` : '';
    const res = await apiRequest(`/api/resumes${q}`);
    setData(res);
  };

  useEffect(() => {
    load();
    const timer = setInterval(load, 4000);
    return () => clearInterval(timer);
  }, [filter]);

  const retry = async (id: number) => {
    await apiRequest(`/api/resumes/${id}/retry`, { method: 'POST' });
    load();
  };

  const remove = async (id: number) => {
    await apiRequest(`/api/resumes/${id}`, { method: 'DELETE' });
    load();
  };

  const s = data.summary || {};

  return (
    <Layout>
      <div className="space-y-5">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h1 className="text-2xl font-bold text-[#191919]">Resume Processing Dashboard</h1>
            <p className="text-sm text-gray-600">Auto-refreshing every 4 seconds with live background task status.</p>
          </div>
          <button onClick={load} className="btn-secondary">
            <RefreshCw className="w-4 h-4" /> Refresh
          </button>
        </div>

        <div className="grid grid-cols-2 sm:grid-cols-5 gap-3">
          {[
            { label: 'Total', val: s.total || 0, key: '' },
            { label: 'Processed', val: s.processed || 0, key: 'processed' },
            { label: 'Processing', val: s.processing || 0, key: 'processing' },
            { label: 'Pending', val: s.pending || 0, key: 'pending' },
            { label: 'Failed', val: s.failed || 0, key: 'failed' },
          ].map((b) => (
            <button
              key={b.label}
              onClick={() => setFilter(b.key)}
              className={`card p-4 text-left cursor-pointer transition ${
                filter === b.key ? 'ring-2 ring-[#0A66C2]' : ''
              }`}
            >
              <p className="text-2xl font-bold text-[#191919]">{b.val}</p>
              <p className="text-xs text-gray-500">{b.label}</p>
            </button>
          ))}
        </div>

        <div className="card overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead className="bg-gray-50 text-xs uppercase text-gray-600 border-b border-gray-200">
                <tr>
                  <th className="text-left p-3">Filename</th>
                  <th className="text-left p-3">Job</th>
                  <th className="text-left p-3">Method</th>
                  <th className="text-left p-3">Status</th>
                  <th className="text-left p-3">Score</th>
                  <th className="text-left p-3">Error / Note</th>
                  <th className="text-right p-3">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-100">
                {data.items?.length === 0 ? (
                  <tr>
                    <td colSpan={7} className="p-8 text-center text-gray-500">
                      No resumes matching this filter.
                    </td>
                  </tr>
                ) : (
                  data.items?.map((r: any) => (
                    <tr key={r.id} className="hover:bg-gray-50">
                      <td className="p-3 font-medium max-w-[200px] truncate">{r.filename}</td>
                      <td className="p-3 text-gray-600">{r.job_title}</td>
                      <td className="p-3 text-xs text-gray-500">{r.extraction_method || '—'}</td>
                      <td className="p-3">
                        <span className="inline-flex items-center gap-1 capitalize text-xs font-semibold">
                          {r.status === 'processed' ? (
                            <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600" />
                          ) : r.status === 'failed' ? (
                            <AlertCircle className="w-3.5 h-3.5 text-red-500" />
                          ) : (
                            <Clock className="w-3.5 h-3.5 text-amber-500" />
                          )}
                          {r.status}
                        </span>
                      </td>
                      <td className="p-3 font-semibold">
                        {r.candidate_id ? (
                          <Link to={`/candidates/${r.candidate_id}`} className="text-[#0A66C2] hover:underline">
                            {r.overall_score}%
                          </Link>
                        ) : (
                          '—'
                        )}
                      </td>
                      <td className="p-3 text-xs text-red-600 max-w-[220px] truncate">
                        {r.error_message || '—'}
                      </td>
                      <td className="p-3 text-right space-x-2">
                        {r.status === 'failed' && (
                          <button
                            onClick={() => retry(r.id)}
                            className="text-xs font-semibold text-[#0A66C2] hover:underline cursor-pointer"
                          >
                            Retry
                          </button>
                        )}
                        <button
                          onClick={() => remove(r.id)}
                          className="p-1 text-gray-400 hover:text-red-600 cursor-pointer"
                          title="Delete resume"
                        >
                          <Trash2 className="w-4 h-4 inline" />
                        </button>
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </Layout>
  );
}
