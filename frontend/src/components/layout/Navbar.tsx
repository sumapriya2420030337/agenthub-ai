import { motion } from 'framer-motion';
import { ArrowRight, Bot, Menu, PlayCircle } from 'lucide-react';
import { Link, useLocation } from 'react-router-dom';
import { Button } from '@/components/ui/Button';
import { appRoutes } from '@/constants/routes';
import { useDemoMode } from '@/context/DemoModeContext';

interface NavbarProps {
  title?: string;
  actions?: React.ReactNode;
  className?: string;
}

export function Navbar({ title = 'AgentHub AI', actions, className }: NavbarProps) {
  const location = useLocation();
  const { isDemoRunning, startDemo, stopDemo } = useDemoMode();

  const currentRoute = appRoutes.find((r) => r.path === location.pathname);
  const displayTitle = currentRoute ? currentRoute.title : title;

  return (
    <motion.header
      initial={{ opacity: 0, y: -10 }}
      animate={{ opacity: 1, y: 0 }}
      className={['glass-panel sticky top-0 z-20 mb-8 px-4 py-3 sm:px-6 rounded-[22px] border border-white/5 bg-zinc-950/45', className].filter(Boolean).join(' ')}
    >
      <div className="flex items-center justify-between gap-4">
        <div className="flex items-center gap-3">
          <div className="rounded-xl border border-indigo-500/25 bg-gradient-to-br from-indigo-500/20 to-purple-500/20 p-2 text-indigo-400">
            <Bot size={16} />
          </div>
          <div>
            <p className="text-sm font-semibold text-white tracking-tight">{displayTitle}</p>
            <p className="text-[10px] uppercase tracking-[0.15em] text-slate-500">Autonomous layer</p>
          </div>
        </div>

        {/* Minimal inline nav links for desktop */}
        <div className="hidden items-center gap-1.5 md:flex">
          {appRoutes.slice(0, 4).map((route) => {
            const active = location.pathname === route.path;
            return (
              <Link key={route.path} to={route.path}>
                <Button variant={active ? 'primary' : 'ghost'} size="sm" className="h-8 rounded-lg text-xs font-medium">
                  {route.label}
                </Button>
              </Link>
            );
          })}
        </div>

        <div className="flex items-center gap-3">
          {actions}
          <Button
            variant={isDemoRunning ? 'secondary' : 'primary'}
            size="sm"
            className="hidden sm:inline-flex h-9 rounded-xl text-xs font-semibold px-4 tracking-wide"
            onClick={() => (isDemoRunning ? stopDemo() : startDemo())}
          >
            {isDemoRunning ? 'Stop Demo' : 'Run Demo'}
            {isDemoRunning ? <PlayCircle size={14} className="text-red-400" /> : <ArrowRight size={14} />}
          </Button>
          <button className="rounded-xl border border-white/5 bg-white/5 p-2 text-slate-400 hover:text-white md:hidden">
            <Menu size={16} />
          </button>
        </div>
      </div>
    </motion.header>
  );
}
