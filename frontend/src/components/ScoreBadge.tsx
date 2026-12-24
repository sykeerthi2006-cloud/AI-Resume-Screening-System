export function getCategoryStyle(category: string) {
  switch (category) {
    case 'Excellent Match':
      return 'bg-emerald-50 text-emerald-700 border-emerald-200';
    case 'Strong Match':
      return 'bg-blue-50 text-[#0A66C2] border-blue-200';
    case 'Moderate Match':
      return 'bg-amber-50 text-amber-700 border-amber-200';
    case 'Low Match':
      return 'bg-rose-50 text-rose-700 border-rose-200';
    default:
      return 'bg-purple-50 text-purple-700 border-purple-200';
  }
}

export function getScoreColor(score: number) {
  if (score >= 85) return 'text-emerald-700';
  if (score >= 70) return 'text-[#0A66C2]';
  if (score >= 50) return 'text-amber-600';
  return 'text-rose-600';
}

export function getBarColor(score: number) {
  if (score >= 85) return 'bg-emerald-500';
  if (score >= 70) return 'bg-[#0A66C2]';
  if (score >= 50) return 'bg-amber-500';
  return 'bg-rose-500';
}

export function CategoryBadge({ category }: { category: string }) {
  return (
    <span
      className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium border ${getCategoryStyle(
        category
      )}`}
    >
      {category}
    </span>
  );
}

export function ScoreRing({ score, size = 64 }: { score: number; size?: number }) {
  const stroke = 6;
  const radius = (size - stroke) / 2;
  const circ = 2 * Math.PI * radius;
  const offset = circ - (Math.min(100, Math.max(0, score)) / 100) * circ;
  const color = score >= 85 ? '#059669' : score >= 70 ? '#0A66C2' : score >= 50 ? '#D97706' : '#E11D48';

  return (
    <div className="relative inline-flex items-center justify-center" style={{ width: size, height: size }}>
      <svg width={size} height={size} className="-rotate-90">
        <circle cx={size / 2} cy={size / 2} r={radius} stroke="#E5E7EB" strokeWidth={stroke} fill="none" />
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          stroke={color}
          strokeWidth={stroke}
          strokeLinecap="round"
          strokeDasharray={circ}
          strokeDashoffset={offset}
          fill="none"
          className="transition-all duration-500"
        />
      </svg>
      <span className="absolute font-bold text-sm" style={{ color }}>
        {Math.round(score)}%
      </span>
    </div>
  );
}
