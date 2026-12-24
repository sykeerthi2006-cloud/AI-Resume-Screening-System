import { useEffect, useState } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import {
  BarChart3,
  Bell,
  Briefcase,
  FileBarChart2,
  FileSearch,
  Home,
  LogOut,
  Search,
  Settings,
  Users,
  BookmarkCheck,
  GitCompare,
} from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { apiRequest } from '../services/api';

export function Navbar() {
  const { user, logout } = useAuth();
  const location = useLocation();
  const navigate = useNavigate();
  const [unread, setUnread] = useState(0);
  const [searchQuery, setSearchQuery] = useState('');
  const [menuOpen, setMenuOpen] = useState(false);

  useEffect(() => {
    if (!user) return;
    let mounted = true;
    const fetchUnread = async () => {
      try {
        const res = await apiRequest<{ unread_count: number }>('/api/notifications');
        if (mounted) setUnread(res.unread_count || 0);
      } catch {
        // ignore transient error
      }
    };
    fetchUnread();
    const timer = setInterval(fetchUnread, 25000);
    return () => {
      mounted = false;
      clearInterval(timer);
    };
  }, [user, location.pathname]);

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    if (searchQuery.trim()) {
      navigate(`/rankings?search=${encodeURIComponent(searchQuery.trim())}`);
    }
  };

  const navItems = [
    { to: '/dashboard', label: 'Home', icon: Home },
    { to: '/jobs', label: 'Jobs', icon: Briefcase },
    { to: '/rankings', label: 'Candidates', icon: Users },
    { to: '/screen', label: 'Screening', icon: FileSearch },
    { to: '/compare', label: 'Compare', icon: GitCompare },
    { to: '/shortlisted', label: 'Shortlist', icon: BookmarkCheck },
    { to: '/analytics', label: 'Analytics', icon: BarChart3 },
    { to: '/reports', label: 'Reports', icon: FileBarChart2 },
  ];

  const isActive = (path: string) =>
    location.pathname === path || (path !== '/dashboard' && location.pathname.startsWith(path));

  const initials = (user?.full_name || 'R')
    .split(' ')
    .map((p) => p[0])
    .join('')
    .slice(0, 2)
    .toUpperCase();

  return (
    <header className="sticky top-0 z-40 bg-white border-b border-[#e0dfdc] shadow-[0_1px_2px_rgba(0,0,0,0.03)]">
      <div className="max-w-[1280px] mx-auto px-4 h-[56px] flex items-center justify-between gap-3">
        {/* Left: Brand + Search */}
        <div className="flex items-center gap-3 min-w-0">
          <Link to="/dashboard" className="flex items-center gap-2 shrink-0">
            <div className="w-9 h-9 rounded-md bg-[#0A66C2] text-white font-bold flex items-center justify-center text-base shadow-sm">
              TS
            </div>
            <span className="hidden lg:inline font-bold text-[15px] text-[#0A66C2] tracking-tight">
              TalentScreen<span className="text-[#191919]"> AI</span>
            </span>
          </Link>

          <form onSubmit={handleSearch} className="relative hidden md:block w-[220px] lg:w-[260px]">
            <Search className="w-4 h-4 text-gray-500 absolute left-3 top-1/2 -translate-y-1/2" />
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="Search candidates..."
              className="w-full bg-[#EEF3F8] text-sm pl-9 pr-3 py-1.5 rounded-md border border-transparent focus:border-[#0A66C2] focus:bg-white focus:outline-none transition"
            />
          </form>
        </div>

        {/* Center/Right: Navigation Icons */}
        <nav className="flex items-center gap-0.5 lg:gap-1 overflow-x-auto">
          {navItems.map(({ to, label, icon: Icon }) => (
            <Link
              key={to}
              to={to}
              className={`nav-item h-[56px] ${isActive(to) ? 'nav-item-active' : ''}`}
            >
              <Icon className="w-[19px] h-[19px]" strokeWidth={isActive(to) ? 2.2 : 1.75} />
              <span className="hidden sm:inline">{label}</span>
            </Link>
          ))}

          <Link
            to="/notifications"
            className={`nav-item h-[56px] relative ${isActive('/notifications') ? 'nav-item-active' : ''}`}
          >
            <div className="relative">
              <Bell className="w-[19px] h-[19px]" strokeWidth={isActive('/notifications') ? 2.2 : 1.75} />
              {unread > 0 && (
                <span className="absolute -top-1.5 -right-2 bg-[#CC1016] text-white text-[10px] font-bold rounded-full min-w-[16px] h-[16px] px-1 flex items-center justify-center">
                  {unread > 99 ? '99+' : unread}
                </span>
              )}
            </div>
            <span className="hidden sm:inline">Alerts</span>
          </Link>

          {/* Profile dropdown */}
          <div className="relative pl-1 border-l border-gray-200 ml-1">
            <button
              onClick={() => setMenuOpen((o) => !o)}
              className="nav-item h-[56px] cursor-pointer"
              aria-label="Recruiter Profile"
            >
              <div className="w-6 h-6 rounded-full bg-[#0A66C2] text-white text-[10px] font-bold flex items-center justify-center">
                {initials}
              </div>
              <span className="hidden sm:inline">Me ▾</span>
            </button>

            {menuOpen && (
              <>
                <div className="fixed inset-0 z-30" onClick={() => setMenuOpen(false)} />
                <div className="absolute right-0 mt-1 w-64 bg-white border border-[#e0dfdc] rounded-lg shadow-xl z-40 py-2">
                  <div className="px-4 py-2 border-b border-gray-100">
                    <div className="flex items-center gap-3">
                      <div className="w-10 h-10 rounded-full bg-[#0A66C2] text-white font-bold flex items-center justify-center">
                        {initials}
                      </div>
                      <div className="min-w-0">
                        <p className="font-semibold text-sm text-[#191919] truncate">{user?.full_name}</p>
                        <p className="text-xs text-gray-500 truncate">{user?.title || 'Recruiter'}</p>
                      </div>
                    </div>
                  </div>
                  <Link
                    to="/settings"
                    onClick={() => setMenuOpen(false)}
                    className="flex items-center gap-2.5 px-4 py-2 text-sm text-gray-700 hover:bg-gray-50"
                  >
                    <Settings className="w-4 h-4 text-gray-500" />
                    Profile & Scoring Settings
                  </Link>
                  <button
                    onClick={() => {
                      setMenuOpen(false);
                      logout();
                      navigate('/login');
                    }}
                    className="w-full flex items-center gap-2.5 px-4 py-2 text-sm text-red-600 hover:bg-red-50 cursor-pointer"
                  >
                    <LogOut className="w-4 h-4" />
                    Sign Out
                  </button>
                </div>
              </>
            )}
          </div>
        </nav>
      </div>
    </header>
  );
}
