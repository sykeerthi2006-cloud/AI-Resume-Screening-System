import { Link } from 'react-router-dom';
import {
  ArrowRight,
  BarChart3,
  CheckCircle2,
  FileSearch,
  GitCompare,
  ShieldCheck,
  Sparkles,
  UploadCloud,
} from 'lucide-react';
import { useAuth } from '../context/AuthContext';

export function LandingPage() {
  const { user } = useAuth();

  return (
    <div className="min-h-screen bg-[#F3F2EF] flex flex-col">
      {/* Top public navbar */}
      <header className="bg-white border-b border-[#e0dfdc] sticky top-0 z-30">
        <div className="max-w-[1180px] mx-auto px-4 h-16 flex items-center justify-between">
          <div className="flex items-center gap-2.5">
            <div className="w-9 h-9 rounded-md bg-[#0A66C2] text-white font-bold flex items-center justify-center text-base">
              TS
            </div>
            <div>
              <span className="font-bold text-lg text-[#0A66C2] tracking-tight">TalentScreen</span>
              <span className="font-bold text-lg text-[#191919]"> AI</span>
            </div>
          </div>
          <div className="flex items-center gap-3">
            {user ? (
              <Link to="/dashboard" className="btn-primary">
                Open Dashboard <ArrowRight className="w-4 h-4" />
              </Link>
            ) : (
              <>
                <Link to="/login" className="btn-ghost font-semibold text-gray-700">
                  Sign in
                </Link>
                <Link to="/register" className="btn-secondary">
                  Join now
                </Link>
              </>
            )}
          </div>
        </div>
      </header>

      {/* Hero section */}
      <main className="flex-1">
        <section className="bg-white border-b border-[#e0dfdc]">
          <div className="max-w-[1180px] mx-auto px-4 py-16 grid lg:grid-cols-12 gap-10 items-center">
            <div className="lg:col-span-7 space-y-6">
              <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-[#E8F3FF] text-[#0A66C2] text-xs font-semibold">
                <Sparkles className="w-3.5 h-3.5" />
                Explainable AI-Powered Talent Screening Platform
              </div>
              <h1 className="text-4xl sm:text-5xl font-bold text-[#191919] leading-tight tracking-tight">
                Screen hundreds of resumes with{' '}
                <span className="text-[#0A66C2]">transparent, fair AI</span>
              </h1>
              <p className="text-lg text-gray-600 max-w-2xl leading-relaxed">
                Parse PDF, DOCX, and TXT resumes in bulk, analyze job descriptions automatically,
                compare candidates semantically, and rank applicants with full score explainability
                and evidence snippets — built for modern recruiting teams.
              </p>
              <div className="flex flex-wrap gap-3 pt-2">
                <Link to={user ? '/dashboard' : '/register'} className="btn-primary px-6 py-3 text-base">
                  Get Started Free <ArrowRight className="w-4 h-4" />
                </Link>
                <Link to="/login" className="btn-secondary px-6 py-3 text-base">
                  Recruiter Sign In
                </Link>
              </div>
              <div className="flex flex-wrap items-center gap-5 pt-2 text-sm text-gray-600">
                <span className="flex items-center gap-1.5">
                  <CheckCircle2 className="w-4 h-4 text-emerald-600" /> Local NLP & TF-IDF Engine
                </span>
                <span className="flex items-center gap-1.5">
                  <CheckCircle2 className="w-4 h-4 text-emerald-600" /> PDF / DOCX / TXT Batch Upload
                </span>
                <span className="flex items-center gap-1.5">
                  <CheckCircle2 className="w-4 h-4 text-emerald-600" /> Responsible & Bias-Reduced
                </span>
              </div>
            </div>

            <div className="lg:col-span-5">
              <div className="card p-6 space-y-4 bg-gradient-to-br from-white to-[#F8FAFC]">
                <div className="flex items-center justify-between border-b border-gray-100 pb-3">
                  <div>
                    <p className="text-xs font-semibold text-[#0A66C2] uppercase tracking-wider">
                      Scoring Breakdown
                    </p>
                    <h3 className="text-base font-bold text-[#191919]">Transparent Weighted Model</h3>
                  </div>
                  <span className="px-2.5 py-1 rounded-full bg-emerald-50 text-emerald-700 text-xs font-bold border border-emerald-200">
                    100% Configurable
                  </span>
                </div>
                {[
                  { label: 'Technical Skills Match', pct: 35, color: 'bg-[#0A66C2]' },
                  { label: 'Relevant Work Experience', pct: 20, color: 'bg-indigo-500' },
                  { label: 'Educational Qualification', pct: 15, color: 'bg-sky-500' },
                  { label: 'Projects & Internships', pct: 15, color: 'bg-emerald-500' },
                  { label: 'Certifications & Additional', pct: 10, color: 'bg-amber-500' },
                  { label: 'JD Semantic Similarity', pct: 5, color: 'bg-purple-500' },
                ].map((item) => (
                  <div key={item.label} className="space-y-1">
                    <div className="flex justify-between text-xs font-medium text-gray-700">
                      <span>{item.label}</span>
                      <span className="font-bold">{item.pct}%</span>
                    </div>
                    <div className="h-2 bg-gray-100 rounded-full overflow-hidden">
                      <div className={`h-full ${item.color} rounded-full`} style={{ width: `${item.pct * 2.5}%` }} />
                    </div>
                  </div>
                ))}
                <div className="mt-3 p-3 rounded-lg bg-amber-50 border border-amber-200 flex gap-2 text-xs text-amber-800">
                  <ShieldCheck className="w-4 h-4 shrink-0 mt-0.5" />
                  <span>
                    Excludes protected personal attributes. Supports human-in-the-loop decisions only.
                  </span>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* Features grid */}
        <section className="max-w-[1180px] mx-auto px-4 py-14">
          <div className="text-center mb-10">
            <h2 className="text-2xl font-bold text-[#191919]">
              Everything recruiters need to shortlist with confidence
            </h2>
            <p className="text-gray-600 mt-1">
              Designed with a familiar, professional recruiter workflow inspired by modern talent networks.
            </p>
          </div>
          <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-5">
            {[
              {
                icon: UploadCloud,
                title: 'Batch Resume Upload',
                desc: 'Upload 100+ PDF, DOCX, or TXT resumes with duplicate detection and live background processing.',
              },
              {
                icon: FileSearch,
                title: 'Real NLP Extraction',
                desc: 'Extracts skills, experience, education, projects, certifications, and exact evidence snippets.',
              },
              {
                icon: GitCompare,
                title: 'Side-by-Side Compare',
                desc: 'Compare up to 5 candidates across skills, mandatory coverage, experience, and education.',
              },
              {
                icon: BarChart3,
                title: 'Analytics & Reports',
                desc: 'Interactive charts backed by live database records plus downloadable PDF and CSV reports.',
              },
            ].map((f) => (
              <div key={f.title} className="card card-hover p-5">
                <div className="w-10 h-10 rounded-lg bg-[#E8F3FF] text-[#0A66C2] flex items-center justify-center mb-3">
                  <f.icon className="w-5 h-5" />
                </div>
                <h3 className="font-semibold text-[#191919] mb-1">{f.title}</h3>
                <p className="text-sm text-gray-600 leading-relaxed">{f.desc}</p>
              </div>
            ))}
          </div>
        </section>
      </main>

      <footer className="bg-white border-t border-[#e0dfdc] py-5 text-center text-xs text-gray-500">
        AI-generated screening results are recommendations for recruiter review. Final candidate evaluation
        and hiring decisions must be made by authorized human recruiters.
      </footer>
    </div>
  );
}
