import { useEffect, useRef, useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import {
  AlertCircle,
  CheckCircle2,
  Clock,
  FileText,
  Trash2,
  UploadCloud,
  Users,
} from 'lucide-react';
import { Layout } from '../components/Layout';
import { apiRequest } from '../services/api';
import { Job } from '../types';

export function ResumeUploadPage() {
  const [params] = useSearchParams();
  const [jobs, setJobs] = useState<Job[]>([]);
  const [selectedJobId, setSelectedJobId] = useState<string>(params.get('job_id') || '');
  const [files, setFiles] = useState<File[]>([]);
  const [dragActive, setDragActive] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState('');
  const [result, setResult] = useState<any>(null);
  const [statusData, setStatusData] = useState<any>(null);
  const inputRef = useRef<HTMLInputElement | null>(null);

  useEffect(() => {
    apiRequest<Job[]>('/api/jobs').then((list) => {
      setJobs(list);
      if (!selectedJobId && list.length > 0) setSelectedJobId(String(list[0].id));
    });
  }, []);

  const loadStatus = async (jobId: string) => {
    if (!jobId) return;
    try {
      const data = await apiRequest(`/api/resumes?job_id=${jobId}`);
      setStatusData(data);
    } catch {
      // ignore
    }
  };

  useEffect(() => {
    if (!selectedJobId) return;
    loadStatus(selectedJobId);
    const t = setInterval(() => loadStatus(selectedJobId), 4000);
    return () => clearInterval(t);
  }, [selectedJobId]);

  const addFiles = (incoming: FileList | null) => {
    if (!incoming) return;
    const valid: File[] = [];
    const bad: string[] = [];
    Array.from(incoming).forEach((f) => {
      const ext = f.name.split('.').pop()?.toLowerCase() || '';
      if (['pdf', 'docx', 'txt'].includes(ext)) valid.push(f);
      else bad.push(f.name);
    });
    if (bad.length) {
      setError(`Skipped unsupported file(s): ${bad.join(', ')}. Allowed: PDF, DOCX, TXT.`);
    } else {
      setError('');
    }
    setFiles((prev) => {
      const keys = new Set(prev.map((p) => `${p.name}_${p.size}`));
      return [...prev, ...valid.filter((v) => !keys.has(`${v.name}_${v.size}`))];
    });
  };

  const handleUpload = async () => {
    if (!selectedJobId) {
      setError('Please select a job opening first.');
      return;
    }
    if (!files.length) {
      setError('Please add at least one resume file.');
      return;
    }
    setError('');
    setResult(null);
    setUploading(true);
    try {
      const fd = new FormData();
      fd.append('job_id', selectedJobId);
      files.forEach((f) => fd.append('files', f));
      const res = await apiRequest('/api/resumes/upload', {
        method: 'POST',
        body: fd,
      });
      setResult(res);
      setFiles([]);
      loadStatus(selectedJobId);
    } catch (err: any) {
      setError(err.message || 'Upload failed.');
    } finally {
      setUploading(false);
    }
  };

  const summary = statusData?.summary || { total: 0, processed: 0, processing: 0, pending: 0, failed: 0 };

  return (
    <Layout>
      <div className="space-y-5">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <div>
            <h1 className="text-2xl font-bold text-[#191919]">Resume Screening Workspace</h1>
            <p className="text-sm text-gray-600">
              Upload multiple PDF, DOCX, or TXT resumes simultaneously for automatic NLP parsing and ranking.
            </p>
          </div>
          {selectedJobId && (
            <Link to={`/rankings?job_id=${selectedJobId}`} className="btn-secondary">
              <Users className="w-4 h-4" /> View Ranked Candidates
            </Link>
          )}
        </div>

        {/* Job selector + live counters */}
        <div className="card p-5 space-y-4">
          <div className="flex flex-col sm:flex-row sm:items-center gap-3">
            <label className="text-sm font-semibold text-gray-700 shrink-0">Target Job Opening:</label>
            <select
              value={selectedJobId}
              onChange={(e) => setSelectedJobId(e.target.value)}
              className="input-field max-w-md"
            >
              {jobs.length === 0 && <option value="">No jobs available — create one first</option>}
              {jobs.map((j) => (
                <option key={j.id} value={j.id}>
                  {j.title} — {j.company_name}
                </option>
              ))}
            </select>
            {jobs.length === 0 && (
              <Link to="/jobs/create" className="btn-primary text-xs">
                Create Job First
              </Link>
            )}
          </div>

          <div className="grid grid-cols-2 sm:grid-cols-5 gap-3 pt-2">
            {[
              { label: 'Total Uploaded', val: summary.total, cls: 'text-[#191919]' },
              { label: 'Processed', val: summary.processed, cls: 'text-emerald-700' },
              { label: 'Processing', val: summary.processing, cls: 'text-[#0A66C2]' },
              { label: 'Pending', val: summary.pending, cls: 'text-amber-600' },
              { label: 'Failed', val: summary.failed, cls: 'text-red-600' },
            ].map((s) => (
              <div key={s.label} className="bg-[#F8FAFC] border border-gray-100 rounded-lg p-3 text-center">
                <p className={`text-xl font-bold ${s.cls}`}>{s.val}</p>
                <p className="text-xs text-gray-500">{s.label}</p>
              </div>
            ))}
          </div>
        </div>

        {/* Drag & drop zone */}
        <div
          onDragOver={(e) => {
            e.preventDefault();
            setDragActive(true);
          }}
          onDragLeave={() => setDragActive(false)}
          onDrop={(e) => {
            e.preventDefault();
            setDragActive(false);
            addFiles(e.dataTransfer.files);
          }}
          className={`card p-10 text-center border-2 border-dashed transition ${
            dragActive ? 'border-[#0A66C2] bg-[#E8F3FF]/50' : 'border-[#cbd5e1] bg-white'
          }`}
        >
          <UploadCloud className="w-12 h-12 text-[#0A66C2] mx-auto mb-3" />
          <h3 className="text-lg font-semibold text-[#191919]">Drag and drop resumes here</h3>
          <p className="text-sm text-gray-500 mt-1 mb-4">
            Supports PDF, DOCX, and TXT files · Batch uploads up to 150 files · Automatic duplicate detection
          </p>
          <input
            ref={inputRef}
            type="file"
            multiple
            accept=".pdf,.docx,.txt"
            onChange={(e) => addFiles(e.target.files)}
            className="hidden"
          />
          <button type="button" onClick={() => inputRef.current?.click()} className="btn-secondary">
            Browse Files
          </button>
        </div>

        {error && (
          <div className="p-3 rounded-lg bg-red-50 border border-red-200 text-red-700 text-sm flex items-start gap-2">
            <AlertCircle className="w-4 h-4 shrink-0 mt-0.5" />
            <span>{error}</span>
          </div>
        )}

        {result && (
          <div className="p-4 rounded-lg bg-emerald-50 border border-emerald-200 text-emerald-800 text-sm space-y-1">
            <div className="flex items-center gap-2 font-semibold">
              <CheckCircle2 className="w-4 h-4" />
              Queued {result.queued_count} resume(s) for background AI parsing and matching!
            </div>
            {result.skipped_duplicates?.length > 0 && (
              <p className="text-xs text-amber-800">
                Skipped {result.skipped_duplicates.length} duplicate(s): {result.skipped_duplicates.join(', ')}
              </p>
            )}
            {result.rejected_files?.length > 0 && (
              <p className="text-xs text-red-700">
                Rejected {result.rejected_files.length} file(s):{' '}
                {result.rejected_files.map((r: any) => `${r.filename} (${r.reason})`).join('; ')}
              </p>
            )}
          </div>
        )}

        {/* Selected files queue before upload */}
        {files.length > 0 && (
          <div className="card p-5 space-y-3">
            <div className="flex items-center justify-between">
              <h3 className="font-semibold text-[#191919]">
                Ready to Screen ({files.length} file{files.length > 1 ? 's' : ''})
              </h3>
              <div className="flex gap-2">
                <button onClick={() => setFiles([])} className="btn-ghost text-xs text-red-600">
                  Clear All
                </button>
                <button onClick={handleUpload} disabled={uploading} className="btn-primary">
                  <UploadCloud className="w-4 h-4" />
                  {uploading ? 'Uploading...' : `Upload & Screen ${files.length} Resume(s)`}
                </button>
              </div>
            </div>
            <div className="max-h-64 overflow-y-auto divide-y divide-gray-100">
              {files.map((f, i) => (
                <div key={`${f.name}-${i}`} className="py-2 flex items-center justify-between text-sm">
                  <div className="flex items-center gap-2 min-w-0">
                    <FileText className="w-4 h-4 text-[#0A66C2] shrink-0" />
                    <span className="truncate font-medium">{f.name}</span>
                    <span className="text-xs text-gray-400 shrink-0">
                      {(f.size / 1024).toFixed(1)} KB
                    </span>
                  </div>
                  <button
                    onClick={() => setFiles((prev) => prev.filter((_, idx) => idx !== i))}
                    className="p-1 text-gray-400 hover:text-red-600 cursor-pointer"
                  >
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Recent processed files for selected job */}
        {statusData?.items?.length > 0 && (
          <div className="card p-5">
            <div className="flex items-center justify-between mb-3">
              <h3 className="font-semibold text-[#191919]">Uploaded Resumes for This Job</h3>
              <Link to="/processing" className="text-xs font-semibold text-[#0A66C2] hover:underline">
                Full Processing Dashboard
              </Link>
            </div>
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead className="bg-gray-50 text-gray-600 text-xs uppercase">
                  <tr>
                    <th className="text-left p-2.5">File</th>
                    <th className="text-left p-2.5">Candidate</th>
                    <th className="text-left p-2.5">Status</th>
                    <th className="text-left p-2.5">Score</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-100">
                  {statusData.items.slice(0, 15).map((r: any) => (
                    <tr key={r.id}>
                      <td className="p-2.5 font-medium truncate max-w-[240px]">{r.filename}</td>
                      <td className="p-2.5">
                        {r.candidate_id ? (
                          <Link to={`/candidates/${r.candidate_id}`} className="text-[#0A66C2] hover:underline">
                            {r.candidate_name}
                          </Link>
                        ) : (
                          <span className="text-gray-400">—</span>
                        )}
                      </td>
                      <td className="p-2.5">
                        <span className="inline-flex items-center gap-1 capitalize text-xs font-medium">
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
                      <td className="p-2.5 font-semibold">
                        {r.overall_score != null ? `${r.overall_score}%` : '—'}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}
      </div>
    </Layout>
  );
}
