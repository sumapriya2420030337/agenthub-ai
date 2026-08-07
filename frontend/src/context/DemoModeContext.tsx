import { createContext, useContext, useEffect, useMemo, useRef, useState } from 'react';
import { motion } from 'framer-motion';
import { useLocation, useNavigate } from 'react-router-dom';

interface DemoStage {
  path: string;
  label: string;
  description: string;
}

interface DemoModeContextValue {
  isDemoRunning: boolean;
  activeStage: DemoStage;
  startDemo: () => void;
  stopDemo: () => void;
}

const demoStages: DemoStage[] = [
  { path: '/marketplace', label: 'Marketplace', description: 'Revealing the best services and live demand signals.' },
  { path: '/broker', label: 'Broker', description: 'Routing the request to the strongest provider match.' },
  { path: '/live-commerce', label: 'Live Commerce', description: 'Executing the transaction pipeline in motion.' },
  { path: '/dashboard', label: 'Mission Control', description: 'Summarizing network health and system telemetry.' },
];

const DemoModeContext = createContext<DemoModeContextValue | undefined>(undefined);

export function DemoModeProvider({ children }: { children: React.ReactNode }) {
  const navigate = useNavigate();
  const location = useLocation();
  const [isDemoRunning, setIsDemoRunning] = useState(false);
  const [activeStageIndex, setActiveStageIndex] = useState(0);
  const timerRef = useRef<number | null>(null);

  const clearTimer = () => {
    if (timerRef.current !== null) {
      window.clearTimeout(timerRef.current);
      timerRef.current = null;
    }
  };

  const startDemo = () => {
    clearTimer();
    setActiveStageIndex(0);
    setIsDemoRunning(true);
    navigate('/marketplace', { replace: false });
  };

  const stopDemo = () => {
    clearTimer();
    setIsDemoRunning(false);
    setActiveStageIndex(0);
  };

  useEffect(() => {
    if (!isDemoRunning) {
      return;
    }

    const currentStage = demoStages[activeStageIndex];
    if (location.pathname !== currentStage.path) {
      navigate(currentStage.path, { replace: false });
      return;
    }

    clearTimer();
    timerRef.current = window.setTimeout(() => {
      if (activeStageIndex >= demoStages.length - 1) {
        stopDemo();
        return;
      }

      setActiveStageIndex((value) => value + 1);
    }, 2200);

    return clearTimer;
  }, [activeStageIndex, isDemoRunning, location.pathname, navigate]);

  useEffect(() => {
    return () => clearTimer();
  }, []);

  const activeStage = useMemo(() => demoStages[activeStageIndex] ?? demoStages[0], [activeStageIndex]);

  return (
    <DemoModeContext.Provider value={{ isDemoRunning, activeStage, startDemo, stopDemo }}>
      {children}
      {isDemoRunning ? (
        <motion.div
          initial={{ opacity: 0, y: 12 }}
          animate={{ opacity: 1, y: 0 }}
          exit={{ opacity: 0, y: 12 }}
          className="fixed inset-x-4 bottom-4 z-40 mx-auto max-w-2xl rounded-[28px] border border-sky-400/20 bg-slate-900/90 p-4 shadow-2xl shadow-sky-500/10 backdrop-blur"
        >
          <div className="flex items-start justify-between gap-4">
            <div>
              <p className="text-xs font-medium uppercase tracking-[0.3em] text-sky-300">Presentation mode</p>
              <p className="mt-2 text-lg font-semibold text-white">{activeStage.label}</p>
              <p className="mt-1 text-sm text-slate-300">{activeStage.description}</p>
            </div>
            <button
              onClick={stopDemo}
              className="rounded-full border border-white/10 bg-white/5 px-3 py-1 text-sm text-slate-300 transition hover:bg-white/10"
            >
              Stop
            </button>
          </div>
          <div className="mt-4 h-2 overflow-hidden rounded-full bg-white/10">
            <motion.div
              key={activeStage.label}
              initial={{ width: 0 }}
              animate={{ width: `${((activeStageIndex + 1) / demoStages.length) * 100}%` }}
              transition={{ duration: 0.4, ease: 'easeOut' }}
              className="h-full rounded-full bg-gradient-to-r from-sky-500 to-violet-500"
            />
          </div>
        </motion.div>
      ) : null}
    </DemoModeContext.Provider>
  );
}

export function useDemoMode() {
  const context = useContext(DemoModeContext);
  if (!context) {
    throw new Error('useDemoMode must be used within a DemoModeProvider');
  }
  return context;
}
