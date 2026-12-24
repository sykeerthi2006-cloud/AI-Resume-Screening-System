import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Bell, CheckCheck, CheckCircle2, Info, AlertTriangle, XCircle } from 'lucide-react';
import { Layout } from '../components/Layout';
import { apiRequest } from '../services/api';
import { NotificationItem } from '../types';

export function NotificationsPage() {
  const [items, setItems] = useState<NotificationItem[]>([]);

  const load = async () => {
    const res = await apiRequest<{ items: NotificationItem[] }>('/api/notifications');
    setItems(res.items);
  };

  useEffect(() => {
    load();
  }, []);

  const markRead = async (id: number) => {
    await apiRequest(`/api/notifications/${id}/read`, { method: 'POST' });
    load();
  };

  const markAllRead = async () => {
    await apiRequest('/api/notifications/read-all', { method: 'POST' });
    load();
  };

  const iconFor = (level: string) => {
    if (level === 'success') return <CheckCircle2 className="w-5 h-5 text-emerald-600 shrink-0" />;
    if (level === 'warning') return <AlertTriangle className="w-5 h-5 text-amber-500 shrink-0" />;
    if (level === 'error') return <XCircle className="w-5 h-5 text-red-500 shrink-0" />;
    return <Info className="w-5 h-5 text-[#0A66C2] shrink-0" />;
  };

  return (
    <Layout>
      <div className="max-w-3xl mx-auto space-y-4">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold text-[#191919]">Notifications</h1>
            <p className="text-sm text-gray-600">Updates on resume batches, shortlists, and report exports.</p>
          </div>
          <button onClick={markAllRead} className="btn-secondary text-xs">
            <CheckCheck className="w-4 h-4" /> Mark all read
          </button>
        </div>

        <div className="card divide-y divide-gray-100">
          {items.length === 0 ? (
            <div className="p-10 text-center text-gray-500">
              <Bell className="w-8 h-8 mx-auto mb-2 text-gray-300" />
              <p>You're all caught up!</p>
            </div>
          ) : (
            items.map((n) => (
              <div
                key={n.id}
                className={`p-4 flex items-start justify-between gap-3 ${n.is_read ? 'bg-white' : 'bg-[#E8F3FF]/40'}`}
              >
                <div className="flex gap-3">
                  {iconFor(n.level)}
                  <div>
                    <p className="text-sm font-semibold text-[#191919]">{n.title}</p>
                    <p className="text-xs text-gray-600 mt-0.5">{n.message}</p>
                    <div className="flex items-center gap-3 mt-1 text-[11px] text-gray-400">
                      <span>{new Date(n.created_at).toLocaleString()}</span>
                      {n.link && (
                        <Link to={n.link} className="text-[#0A66C2] font-medium hover:underline">
                          View →
                        </Link>
                      )}
                    </div>
                  </div>
                </div>
                {!n.is_read && (
                  <button
                    onClick={() => markRead(n.id)}
                    className="text-xs text-[#0A66C2] font-medium hover:underline shrink-0 cursor-pointer"
                  >
                    Mark read
                  </button>
                )}
              </div>
            ))
          )}
        </div>
      </div>
    </Layout>
  );
}
