import { motion } from 'framer-motion';
import { Link, useLocation } from 'react-router-dom';
import {
  Activity,
  Compass,
  Rocket,
  Bot,
  Cpu,
  Layers,
  Wallet,
  CircleDollarSign,
  Settings,
  Sparkles,
} from 'lucide-react';
import { appRoutes } from '@/constants/routes';

interface SidebarProps {
  className?: string;
}

const iconMap: Record<string, React.ComponentType<{ size?: number; className?: string }>> = {
  '/': Sparkles,
  '/marketplace': Compass,
  '/publish': Rocket,
  '/broker': Bot,
  '/live-commerce': Activity,
  '/dashboard': Cpu,
  '/providers': Layers,
  '/wallet': Wallet,
  '/transactions': CircleDollarSign,
  '/settings': Settings,
};

export function Sidebar({ className }: SidebarProps) {
  const location = useLocation();

  return (
    <motion.aside
      initial={{ opacity: 0, x: -16 }}
      animate={{ opacity: 1, x: 0 }}
      transition={{ duration: 0.35, ease: 'easeOut' }}
      className={['glass-panel hidden w-72 shrink-0 rounded-[28px] p-4 lg:block border border-white/5 bg-zinc-950/45', className].filter(Boolean).join(' ')}
    >
      <div className="mb-6 rounded-2xl border border-white/5 bg-gradient-to-br from-indigo-500/5 to-violet-500/5 p-4">
        <p className="text-xs font-semibold uppercase tracking-[0.25em] text-slate-500">Autonomous Core</p>
        <p className="mt-1 text-lg font-semibold text-white tracking-tight">AI Commerce OS</p>
      </div>

      <nav className="space-y-1">
        {appRoutes.map((route) => {
          const Icon = iconMap[route.path] ?? Sparkles;
          const active = location.pathname === route.path;

          return (
            <Link
              key={route.path}
              to={route.path}
              className={`flex w-full items-center gap-3 rounded-xl px-3.5 py-2.5 text-left text-sm font-medium transition-all duration-200 ${
                active
                  ? 'bg-white/5 text-white border border-white/5 shadow-md'
                  : 'text-slate-400 border border-transparent hover:bg-white/5 hover:text-slate-200'
              }`}
            >
              <Icon size={16} className={active ? 'text-indigo-400' : 'text-slate-500'} />
              {route.label}
            </Link>
          );
        })}
      </nav>
    </motion.aside>
  );
}
