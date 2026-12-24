import { useEffect, useState } from 'react';
import { Download, FileBarChart2, FileSpreadsheet, FileText, Trash2 } from 'lucide-react';
import { Layout } from '../components/Layout';
import { apiRequest, downloadAuthenticatedFile } from '../services/api';
import { Job, ReportItem } from '../types';

export function ReportsPage() {
  const [jobs, setJobs] = useState<Job[]>([]);
  const [reports, setReports] = useState<ReportItem[]>([]);
  const [jobId, setJobId] = useState('');
  const [format, setFormat] = useState<'pdf' | 'csv'>('pdf');
  const [title, setTitle] = useState('');
  const [generating, setGenerating] = useState(false);

  const load = async () => {
    const [j, r] = await Promise.all([
      apiRequest<Job[]>('/api/jobs'),
      apiRequest<ReportItem[]>('/api/reports'),
    ]);
    setJobs(j);
    setReports(r);
  };

  useEffect(() => {
    load();
  }, []);

  const generate = async (e: React.FormEvent) => {
    e.preventDefault();
    setGenerating(true);
    try {
      await apiRequest('/api/reports/generate', {
        method: 'POST',
        body: JSON.stringify({
          job_id: jobId ? Number(jobId) : null,
          report_format: format,
          title: title.trim() || null,
        }),
      });
      setTitle('');
      load();
    } finally {
      setGenerating(false);
    }
  };

  const remove = async (id: number) => {
    await apiRequest(`/api/reports/${id}`, { method: 'DELETE' });
    load();
  };

  return (
    <Layout>
      <div className="space-y-5">
        <div>
          <h1 className="text-2xl font-bold text-[#191919]">Screening Reports</h1>
          <p className="text-sm text-gray-600">
            Generate downloadable PDF and CSV reports including rankings, scores, matched/missing skills, and explanations.
          </p>
        </div>

        <form onSubmit={generate} className="card p-6 grid sm:grid-cols-4 gap-4 items-end">
          <div>
            <label className="block text-xs font-semibold text-gray-600 mb-1">Job Scope</label>
            <select value={jobId} onChange={(e) => setJobId(e.target.value)} className="input-field">
              <option value="">All Job Openings</option>
              {jobs.map((j) => (
                <option key={j.id} value={j.id}>
                  {j.title}
                </option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-xs font-semibold text-gray-600 mb-1">Format</label>
            <select value={format} onChange={(e) => setFormat(e.target.value as 'pdf' | 'csv')} className="input-field">
              <option value="pdf">PDF Report</option>
              <option value="csv">CSV Spreadsheet</option>
            </select>
          </div>
          <div>
            <label className="block text-xs font-semibold text-gray-600 mb-1">Custom Title (optional)</label>
            <input
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              placeholder="Q4 ML Engineer Shortlist"
              className="input-field"
            />
          </div>
          <button type="submit" disabled={generating} className="btn-primary h-[38px]">
            <FileBarChart2 className="w-4 h-4" /> {generating ? 'Generating...' : 'Generate Report'}
          </button>
        </form>

        <div className="card overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead className="bg-gray-50 border-b border-gray-200 text-xs uppercase text-gray-600">
                <tr>
                  <th className="text-left p-3">Report Title</th>
                  <th className="text-left p-3">Job</th>
                  <th className="text-left p-3">Format</th>
                  <th className="text-left p-3">Candidates</th>
                  <th className="text-left p-3">Created</th>
                  <th className="text-right p-3">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-100">
                {reports.length === 0 ? (
                  <tr>
                    <td colSpan={6} className="p-8 text-center text-gray-500">
                      No reports generated yet. Use the form above to export PDF or CSV results.
                    </td>
                  </tr>
                ) : (
                  reports.map((r) => (
                    <tr key={r.id} className="hover:bg-gray-50">
                      <td className="p-3 font-semibold flex items-center gap-2">
                        {r.report_format === 'pdf' ? (
                          <FileText className="w-4 h-4 text-rose-600" />
                        ) : (
                          <FileSpreadsheet className="w-4 h-4 text-emerald-600" />
                        )}
                        {r.title}
                      </td>
                      <td className="p-3 text-gray-600">{r.job_title}</td>
                      <td className="p-3 uppercase text-xs font-bold text-gray-600">{r.report_format}</td>
                      <td className="p-3">{r.candidate_count}</td>
                      <td className="p-3 text-xs text-gray-500">
                        {new Date(r.created_at).toLocaleString()}
                      </td>
                      <td className="p-3 text-right space-x-2">
                        <button
                          onClick={() =>
                            downloadAuthenticatedFile(
                              `/api/reports/${r.id}/download`,
                              `${r.title.replace(/\s+/g, '_')}.${r.report_format}`
                            )
                          }
                          className="btn-secondary py-1 px-3 text-xs"
                        >
                          <Download className="w-3.5 h-3.5" /> Download
                        </button>
                        <button
                          onClick={() => remove(r.id)}
                          className="p-1.5 text-gray-400 hover:text-red-600 cursor-pointer"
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
