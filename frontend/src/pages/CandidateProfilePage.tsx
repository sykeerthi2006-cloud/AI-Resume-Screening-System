import { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import {
  Award,
  Bookmark,
  BookmarkCheck,
  Briefcase,
  CheckCircle2,
  Download,
  Edit3,
  ExternalLink,
  FileText,
  GraduationCap,
  Mail,
  MapPin,
  Phone,
  ShieldCheck,
  AlertTriangle,
  Send,
} from 'lucide-react';
import { Layout } from '../components/Layout';
import { LoadingSkeleton } from '../components/LoadingSkeleton';
import { CategoryBadge, ScoreRing, getBarColor } from '../components/ScoreBadge';
import { apiRequest, downloadAuthenticatedFile } from '../services/api';
import { CandidateProfile } from '../types';

export function CandidateProfilePage() {
  const { id } = useParams();
  const [cand, setCand] = useState<CandidateProfile | null>(null);
  const [loading, setLoading] = useState(true);
  const [noteText, setNoteText] = useState('');
  const [showRaw, setShowRaw] = useState(false);
  const [editing, setEditing] = useState(false);
  const [editForm, setEditForm] = useState({ full_name: '', email: '', phone: '', location: '', total_experience_years: 0 });

  const loadProfile = async () => {
    setLoading(true);
    try {
      const data = await apiRequest<CandidateProfile>(`/api/candidates/${id}`);
      setCand(data);
      setEditForm({
        full_name: data.full_name || '',
        email: data.email || '',
        phone: data.phone || '',
        location: data.location || '',
        total_experience_years: data.total_experience_years || 0,
      });
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadProfile();
  }, [id]);

  const toggleShortlist = async () => {
    if (!cand) return;
    await apiRequest(`/api/candidates/${cand.id}/shortlist`, { method: 'POST' });
    loadProfile();
  };

  const addNote = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!cand || !noteText.trim()) return;
    await apiRequest(`/api/candidates/${cand.id}/notes`, {
      method: 'POST',
      body: JSON.stringify({ content: noteText.trim() }),
    });
    setNoteText('');
    loadProfile();
  };

  const saveCorrection = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!cand) return;
    await apiRequest(`/api/candidates/${cand.id}/correct`, {
      method: 'PUT',
      body: JSON.stringify(editForm),
    });
    setEditing(false);
    loadProfile();
  };

  if (loading || !cand) {
    return (
      <Layout>
        <LoadingSkeleton rows={6} />
      </Layout>
    );
  }

  const sc = cand.screening;
  const initials = (cand.full_name || 'C')
    .split(' ')
    .map((p) => p[0])
    .join('')
    .slice(0, 2)
    .toUpperCase();

  return (
    <Layout>
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-5 items-start">
        {/* MAIN LINKEDIN-STYLE PROFILE COLUMN */}
        <div className="lg:col-span-8 space-y-4">
          {/* Header card */}
          <div className="card overflow-hidden">
            <div className="h-28 bg-gradient-to-r from-[#0A66C2] via-[#0073B1] to-[#56687A]" />
            <div className="px-6 pb-6">
              <div className="flex flex-wrap items-end justify-between gap-3 -mt-12 mb-3">
                <div className="w-24 h-24 rounded-full bg-[#0A66C2] border-4 border-white text-white text-3xl font-bold flex items-center justify-center shadow-md">
                  {initials}
                </div>
                <div className="flex flex-wrap gap-2">
                  <button onClick={toggleShortlist} className={cand.is_shortlisted ? 'btn-secondary' : 'btn-primary'}>
                    {cand.is_shortlisted ? (
                      <>
                        <BookmarkCheck className="w-4 h-4 text-emerald-600" /> Shortlisted
                      </>
                    ) : (
                      <>
                        <Bookmark className="w-4 h-4" /> Shortlist
                      </>
                    )}
                  </button>
                  <button
                    onClick={() => downloadAuthenticatedFile(`/api/resumes/${cand.resume_id}/download`, cand.filename)}
                    className="btn-ghost border border-gray-300 rounded-full px-4 text-xs"
                  >
                    <Download className="w-3.5 h-3.5" /> Original Resume
                  </button>
                  <button
                    onClick={() => setEditing((v) => !v)}
                    className="btn-ghost border border-gray-300 rounded-full px-4 text-xs"
                  >
                    <Edit3 className="w-3.5 h-3.5" /> Correct Data
                  </button>
                </div>
              </div>

              <div className="flex flex-wrap items-center gap-2">
                <h1 className="text-2xl font-bold text-[#191919]">{cand.full_name}</h1>
                {cand.name_unavailable && (
                  <span className="text-xs px-2 py-0.5 rounded bg-amber-100 text-amber-800">
                    Name unverified
                  </span>
                )}
              </div>
              <p className="text-base text-gray-700 mt-0.5">{cand.headline || 'Professional Candidate'}</p>
              <div className="flex flex-wrap items-center gap-4 text-xs text-gray-500 mt-2">
                {cand.location && (
                  <span className="flex items-center gap-1">
                    <MapPin className="w-3.5 h-3.5" /> {cand.location}
                  </span>
                )}
                {cand.email && (
                  <span className="flex items-center gap-1">
                    <Mail className="w-3.5 h-3.5" /> {cand.email}
                  </span>
                )}
                {cand.phone && (
                  <span className="flex items-center gap-1">
                    <Phone className="w-3.5 h-3.5" /> {cand.phone}
                  </span>
                )}
                <span className="font-semibold text-[#0A66C2]">
                  {cand.total_experience_years} yrs extracted experience
                </span>
              </div>
              <div className="flex flex-wrap gap-3 mt-2 text-xs">
                {cand.linkedin_url && (
                  <a href={cand.linkedin_url} target="_blank" rel="noreferrer" className="text-[#0A66C2] hover:underline flex items-center gap-1">
                    LinkedIn <ExternalLink className="w-3 h-3" />
                  </a>
                )}
                {cand.github_url && (
                  <a href={cand.github_url} target="_blank" rel="noreferrer" className="text-[#0A66C2] hover:underline flex items-center gap-1">
                    GitHub <ExternalLink className="w-3 h-3" />
                  </a>
                )}
                {cand.portfolio_url && (
                  <a href={cand.portfolio_url} target="_blank" rel="noreferrer" className="text-[#0A66C2] hover:underline flex items-center gap-1">
                    Portfolio <ExternalLink className="w-3 h-3" />
                  </a>
                )}
              </div>
              {cand.job && (
                <p className="text-xs text-gray-500 mt-3 pt-2 border-t border-gray-100">
                  Screened for:{' '}
                  <Link to={`/jobs/${cand.job.id}`} className="font-semibold text-[#0A66C2] hover:underline">
                    {cand.job.title}
                  </Link>{' '}
                  at {cand.job.company_name}
                </p>
              )}
            </div>
          </div>

          {editing && (
            <form onSubmit={saveCorrection} className="card p-5 space-y-3 border-2 border-[#0A66C2]/30">
              <h3 className="font-semibold text-sm text-[#191919]">Manual Recruiter Data Correction</h3>
              <div className="grid sm:grid-cols-2 gap-3">
                <input
                  value={editForm.full_name}
                  onChange={(e) => setEditForm({ ...editForm, full_name: e.target.value })}
                  placeholder="Full name"
                  className="input-field"
                />
                <input
                  value={editForm.email}
                  onChange={(e) => setEditForm({ ...editForm, email: e.target.value })}
                  placeholder="Email"
                  className="input-field"
                />
                <input
                  value={editForm.phone}
                  onChange={(e) => setEditForm({ ...editForm, phone: e.target.value })}
                  placeholder="Phone"
                  className="input-field"
                />
                <input
                  value={editForm.location}
                  onChange={(e) => setEditForm({ ...editForm, location: e.target.value })}
                  placeholder="Location"
                  className="input-field"
                />
                <input
                  type="number"
                  step="0.5"
                  value={editForm.total_experience_years}
                  onChange={(e) => setEditForm({ ...editForm, total_experience_years: Number(e.target.value) })}
                  placeholder="Years of experience"
                  className="input-field"
                />
              </div>
              <div className="flex gap-2 justify-end">
                <button type="button" onClick={() => setEditing(false)} className="btn-ghost">
                  Cancel
                </button>
                <button type="submit" className="btn-primary">
                  Save Correction
                </button>
              </div>
            </form>
          )}

          {/* Summary */}
          {cand.summary && (
            <div className="card p-6">
              <h2 className="text-lg font-semibold text-[#191919] mb-2">About</h2>
              <p className="text-sm text-gray-700 whitespace-pre-line leading-relaxed">{cand.summary}</p>
            </div>
          )}

          {/* Work Experience */}
          <div className="card p-6">
            <h2 className="text-lg font-semibold text-[#191919] mb-4 flex items-center gap-2">
              <Briefcase className="w-5 h-5 text-[#0A66C2]" /> Experience
            </h2>
            {cand.experience.length === 0 ? (
              <p className="text-sm text-gray-500">No structured work experience entries detected.</p>
            ) : (
              <div className="space-y-4 divide-y divide-gray-100">
                {cand.experience.map((e, idx) => (
                  <div key={e.id || idx} className={idx > 0 ? 'pt-4' : ''}>
                    <h3 className="font-semibold text-sm text-[#191919]">{e.title || 'Role title unavailable'}</h3>
                    <p className="text-sm text-gray-700">{e.company || 'Company unavailable'}</p>
                    {(e.start_date || e.end_date) && (
                      <p className="text-xs text-gray-500">
                        {e.start_date || '?'} — {e.end_date || '?'}
                      </p>
                    )}
                    {e.description && (
                      <p className="text-xs text-gray-600 mt-1.5 whitespace-pre-line leading-relaxed">
                        {e.description}
                      </p>
                    )}
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Education */}
          <div className="card p-6">
            <h2 className="text-lg font-semibold text-[#191919] mb-4 flex items-center gap-2">
              <GraduationCap className="w-5 h-5 text-[#0A66C2]" /> Education
            </h2>
            {cand.education.length === 0 ? (
              <p className="text-sm text-gray-500">No education entries detected — please verify manually.</p>
            ) : (
              <div className="space-y-3">
                {cand.education.map((ed) => (
                  <div key={ed.id}>
                    <p className="font-semibold text-sm text-[#191919]">
                      {ed.degree || 'Degree unavailable'}
                      {ed.specialization ? ` in ${ed.specialization}` : ''}
                    </p>
                    <p className="text-xs text-gray-600">
                      {ed.institution || 'Institution unavailable'}
                      {ed.graduation_year ? ` · ${ed.graduation_year}` : ''}
                    </p>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Skills */}
          <div className="card p-6">
            <h2 className="text-lg font-semibold text-[#191919] mb-3">Extracted Skills ({cand.skills.length})</h2>
            <div className="flex flex-wrap gap-2">
              {cand.skills.map((s) => {
                const isMatched = sc?.matched_skills.includes(s.skill_name);
                return (
                  <span
                    key={s.id}
                    className={`px-3 py-1 rounded-full text-xs font-medium border ${
                      isMatched
                        ? 'bg-emerald-50 text-emerald-700 border-emerald-200'
                        : 'bg-[#EEF3F8] text-gray-800 border-gray-200'
                    }`}
                  >
                    {s.skill_name}
                  </span>
                );
              })}
              {cand.skills.length === 0 && (
                <p className="text-sm text-gray-500">No taxonomy skills detected.</p>
              )}
            </div>
          </div>

          {/* Projects, Internships & Certifications */}
          {(cand.projects.length > 0 || cand.internships.length > 0 || cand.certifications.length > 0) && (
            <div className="card p-6 space-y-5">
              {cand.projects.length > 0 && (
                <div>
                  <h2 className="text-base font-semibold text-[#191919] mb-2">Projects</h2>
                  <div className="space-y-2">
                    {cand.projects.map((p, i) => (
                      <div key={i} className="text-sm">
                        <p className="font-medium text-gray-900">{p.title}</p>
                        {p.description && <p className="text-xs text-gray-600">{p.description}</p>}
                      </div>
                    ))}
                  </div>
                </div>
              )}
              {cand.internships.length > 0 && (
                <div>
                  <h2 className="text-base font-semibold text-[#191919] mb-2">Internships</h2>
                  <div className="space-y-2">
                    {cand.internships.map((p, i) => (
                      <div key={i} className="text-sm">
                        <p className="font-medium text-gray-900">{p.title}</p>
                        {p.description && <p className="text-xs text-gray-600">{p.description}</p>}
                      </div>
                    ))}
                  </div>
                </div>
              )}
              {cand.certifications.length > 0 && (
                <div>
                  <h2 className="text-base font-semibold text-[#191919] mb-2 flex items-center gap-2">
                    <Award className="w-4 h-4 text-[#0A66C2]" /> Certifications
                  </h2>
                  <ul className="list-disc list-inside text-sm text-gray-700 space-y-1">
                    {cand.certifications.map((c) => (
                      <li key={c.id}>{c.title}</li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          )}

          {/* Evidence & Original Resume Text */}
          <div className="card p-6 space-y-3">
            <div className="flex items-center justify-between">
              <h2 className="text-base font-semibold text-[#191919] flex items-center gap-2">
                <FileText className="w-4 h-4 text-[#0A66C2]" /> Extracted Source Text ({cand.extraction_method})
              </h2>
              <button
                onClick={() => setShowRaw((v) => !v)}
                className="text-xs font-semibold text-[#0A66C2] hover:underline cursor-pointer"
              >
                {showRaw ? 'Hide Raw Text' : 'Show Raw Text'}
              </button>
            </div>
            {showRaw && (
              <pre className="bg-[#F8FAFC] border border-gray-200 rounded-lg p-4 text-xs text-gray-700 whitespace-pre-wrap max-h-96 overflow-y-auto font-sans leading-relaxed">
                {cand.raw_text || 'No raw text stored.'}
              </pre>
            )}
          </div>
        </div>

        {/* RIGHT SIDEBAR: AI Screening Analysis & Notes */}
        <aside className="lg:col-span-4 space-y-4">
          {sc && (
            <div className="card p-5 space-y-4">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-xs font-semibold text-[#0A66C2] uppercase">AI Screening Analysis</p>
                  <CategoryBadge category={sc.category} />
                </div>
                <ScoreRing score={sc.overall_score} size={68} />
              </div>

              <div className="space-y-2.5 pt-2 border-t border-gray-100">
                {[
                  { label: 'Technical Skills', val: sc.technical_skills_score },
                  { label: 'Work Experience', val: sc.experience_score },
                  { label: 'Education', val: sc.education_score },
                  { label: 'Projects & Internships', val: sc.projects_score },
                  { label: 'Certifications & Extra', val: sc.certifications_score },
                  { label: 'Semantic Similarity', val: sc.semantic_similarity_score },
                ].map((m) => (
                  <div key={m.label} className="space-y-1">
                    <div className="flex justify-between text-xs">
                      <span className="text-gray-600">{m.label}</span>
                      <span className="font-bold text-[#191919]">{m.val}%</span>
                    </div>
                    <div className="h-1.5 bg-gray-100 rounded-full overflow-hidden">
                      <div className={`h-full rounded-full ${getBarColor(m.val)}`} style={{ width: `${m.val}%` }} />
                    </div>
                  </div>
                ))}
              </div>

              <p className="text-xs text-gray-600 bg-[#F8FAFC] p-3 rounded-lg border border-gray-100 leading-relaxed">
                {sc.explanation}
              </p>

              {/* Skill Gap Breakdown */}
              <div className="space-y-2 pt-2 border-t border-gray-100 text-xs">
                <div>
                  <p className="font-semibold text-emerald-700 mb-1">Matched Skills ({sc.matched_skills.length})</p>
                  <div className="flex flex-wrap gap-1">
                    {sc.matched_skills.map((s) => (
                      <span key={s} className="px-2 py-0.5 rounded bg-emerald-50 text-emerald-700">
                        {s}
                      </span>
                    ))}
                    {!sc.matched_skills.length && <span className="text-gray-400">None</span>}
                  </div>
                </div>
                {sc.partial_skills.length > 0 && (
                  <div>
                    <p className="font-semibold text-blue-700 mb-1">Related / Semantic Matches</p>
                    <div className="flex flex-wrap gap-1">
                      {sc.partial_skills.map((s) => (
                        <span key={s} className="px-2 py-0.5 rounded bg-blue-50 text-[#0A66C2]">
                          {s}
                        </span>
                      ))}
                    </div>
                  </div>
                )}
                <div>
                  <p className="font-semibold text-rose-700 mb-1">
                    Missing Required Skills ({sc.missing_required_skills.length})
                  </p>
                  <div className="flex flex-wrap gap-1">
                    {sc.missing_required_skills.map((s) => (
                      <span key={s} className="px-2 py-0.5 rounded bg-rose-50 text-rose-700">
                        {s}
                      </span>
                    ))}
                    {!sc.missing_required_skills.length && (
                      <span className="text-emerald-600">All required skills covered</span>
                    )}
                  </div>
                </div>
              </div>

              {/* Strengths & Evaluation Points */}
              <div className="space-y-2 pt-2 border-t border-gray-100 text-xs">
                <p className="font-semibold text-gray-800 flex items-center gap-1">
                  <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600" /> Strengths
                </p>
                <ul className="space-y-1 text-gray-600">
                  {sc.strengths.map((s, i) => (
                    <li key={i}>• {s}</li>
                  ))}
                </ul>
                {sc.areas_to_evaluate.length > 0 && (
                  <>
                    <p className="font-semibold text-gray-800 flex items-center gap-1 pt-2">
                      <AlertTriangle className="w-3.5 h-3.5 text-amber-600" /> Areas for Further Review
                    </p>
                    <ul className="space-y-1 text-gray-600">
                      {sc.areas_to_evaluate.map((s, i) => (
                        <li key={i}>• {s}</li>
                      ))}
                    </ul>
                  </>
                )}
              </div>

              {/* Evidence snippets */}
              {sc.evidence?.length > 0 && (
                <div className="pt-2 border-t border-gray-100 space-y-1.5">
                  <p className="text-xs font-semibold text-gray-800">Match Evidence</p>
                  <div className="max-h-48 overflow-y-auto space-y-1.5">
                    {sc.evidence.slice(0, 8).map((ev, i) => (
                      <div key={i} className="text-[11px] bg-gray-50 p-2 rounded border border-gray-100">
                        <span className="font-semibold text-[#0A66C2]">{ev.requirement}</span> ({ev.type.replace('_', ' ')}):{' '}
                        <span className="text-gray-600">“{ev.snippet}”</span>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              <div className="flex gap-2 p-2.5 rounded-lg bg-amber-50 border border-amber-200 text-[11px] text-amber-800">
                <ShieldCheck className="w-4 h-4 shrink-0" />
                <span>Recommendation only — final decisions require human recruiter review.</span>
              </div>
            </div>
          )}

          {/* Recruiter Notes */}
          <div className="card p-5 space-y-3">
            <h3 className="font-semibold text-sm text-[#191919]">Recruiter Notes & History</h3>
            <form onSubmit={addNote} className="flex gap-2">
              <input
                value={noteText}
                onChange={(e) => setNoteText(e.target.value)}
                placeholder="Add interview or review note..."
                className="input-field text-xs"
              />
              <button type="submit" className="btn-primary px-3 py-1.5">
                <Send className="w-3.5 h-3.5" />
              </button>
            </form>
            <div className="space-y-2 max-h-60 overflow-y-auto">
              {cand.notes.length === 0 ? (
                <p className="text-xs text-gray-500">No notes yet.</p>
              ) : (
                cand.notes.map((n) => (
                  <div key={n.id} className="text-xs bg-gray-50 rounded-lg p-2.5 border border-gray-100">
                    <p className="text-gray-800">{n.content}</p>
                    <p className="text-[10px] text-gray-400 mt-1">
                      {n.note_type.replace('_', ' ')} · {new Date(n.created_at).toLocaleString()}
                    </p>
                  </div>
                ))
              )}
            </div>
          </div>
        </aside>
      </div>
    </Layout>
  );
}
