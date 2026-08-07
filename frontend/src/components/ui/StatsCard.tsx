import { motion } from 'framer-motion';
import { cn } from '@/utils/cn';

interface StatsCardProps {
  title: string;
  value: string;
  trend?: string;
  icon?: React.ReactNode;
  className?: string;
}

export function StatsCard({ title, value, trend, icon, className }: StatsCardProps) {
  return (
    <motion.div
      whileHover={{ y: -2, scale: 1.01 }}
      className={cn('glass-panel rounded-[24px] p-5', className)}
    >
      <div className="flex items-start justify-between">
        <div>
          <p className="text-sm text-slate-400">{title}</p>
          <p className="mt-2 text-3xl font-semibold text-white">{value}</p>
        </div>
        {icon ? <div className="rounded-2xl border border-sky-400/20 bg-sky-500/10 p-2 text-sky-300">{icon}</div> : null}
      </div>
      {trend ? <p className="mt-4 text-sm text-emerald-300">{trend}</p> : null}
    </motion.div>
  );
}
