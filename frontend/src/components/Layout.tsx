import { ShieldCheck } from 'lucide-react';
import { Navbar } from './Navbar';

export function Layout({ children }: { children: React.ReactNode }) {
  return (
    <div className="min-h-screen flex flex-col bg-[#F3F2EF]">
      <Navbar />
      <main className="flex-1 max-w-[1280px] w-full mx-auto px-4 py-5">{children}</main>
      <footer className="border-t border-[#e0dfdc] bg-white mt-8">
        <div className="max-w-[1280px] mx-auto px-4 py-3 flex flex-col sm:flex-row items-center justify-between gap-2 text-xs text-gray-500">
          <div className="flex items-center gap-2 text-amber-800 bg-amber-50 border border-amber-200 rounded-md px-3 py-1.5">
            <ShieldCheck className="w-4 h-4 shrink-0 text-amber-700" />
            <span>
              AI-generated screening results are recommendations for recruiter review. Final candidate
              evaluation and hiring decisions must be made by authorized human recruiters.
            </span>
          </div>
          <span className="shrink-0">TalentScreen AI © {new Date().getFullYear()}</span>
        </div>
      </footer>
    </div>
  );
}
