import { useMemo, useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import {
  ArrowRight,
  CheckCircle2,
  CircleDollarSign,
  Play,
  ShieldCheck,
  Sparkles,
  TimerReset,
  Wallet,
  Activity,
  Search,
  Cpu,
  RefreshCw,
  Lock,
} from 'lucide-react';
import { Button } from '@/components/ui/Button';
import { Card } from '@/components/ui/Card';
import { PageContainer } from '@/components/layout/PageContainer';
import { Badge } from '@/components/ui/Badge';
import { useDemoMode } from '@/context/DemoModeContext';

const pipelineStages = [
  { name: 'Agent Request', desc: 'AI agent initiates capability purchase' },
  { name: 'Registry Search', desc: 'Querying public directory for verified providers' },
  { name: 'AI Broker Decision', desc: 'Evaluating latency, price, and reputation matching' },
  { name: 'HTTP 402 Payment Required', desc: 'x402 protocol triggers paywall handshake' },
  { name: 'Wallet Signing', desc: 'Mock key custody signs transaction block' },
  { name: 'Algorand Confirmation', desc: 'Algorand Testnet confirms payment finality' },
  { name: 'Provider Execution', desc: 'Secure execution token unlocks resource access' },
  { name: 'Response Returned', desc: 'Encrypted result payload delivered to buyer agent' },
  { name: 'Reputation Updated', desc: 'Trust metrics logged to provider registry' },
];

const transactionSummary = {
  hash: '0x9b7f8e3c2d1b0a42a1f8c9d0e2b3c4d5e6f7a8b9c0d1e2f3a4b5c6d7e8f90a42',
  latency: '184ms',
  amount: '0.42 ALGO',
  provider: 'Flux OCR Network',
  service: 'AI Document Extraction',
  status: 'Settled & Audited',
};

export function LiveCommercePage() {
  const { isDemoRunning } = useDemoMode();
  const [completedStages, setCompletedStages] = useState<number[]>([]);
  const [isRunning, setIsRunning] = useState(false);

  const playAnimation = async () => {
    if (isRunning) return;
    setIsRunning(true);
    setCompletedStages([]);

    for (let index = 0; index < pipelineStages.length; index += 1) {
      setCompletedStages((prev) => [...prev, index]);
      await new Promise((resolve) => window.setTimeout(resolve, 800));
    }
    setIsRunning(false);
  };

  useEffect(() => {
    if (isDemoRunning) {
      playAnimation();
    }
  }, [isDemoRunning]);

  const progress = useMemo(
    () => (completedStages.length / pipelineStages.length) * 100,
    [completedStages]
  );

  return (
    <PageContainer title="Live Agent Commerce">
      <div className="grid gap-6 xl:grid-cols-[1.2fr_0.8fr]">
        <Card className="border border-white/5 bg-zinc-950/40 glow-hover">
          <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between border-b border-white/5 pb-5">
            <div>
              <h2 className="text-xl font-semibold text-white tracking-tight">Autonomous Commerce Pipeline</h2>
              <p className="mt-1 text-sm leading-6 text-slate-400">
                Observe the automated interaction flow between buyer agents, the x402 gateway, and the blockchain ledger.
              </p>
            </div>
            <Button
              variant="primary"
              className="h-9 px-4 rounded-xl text-xs font-semibold shrink-0 gap-1.5"
              onClick={playAnimation}
              disabled={isRunning}
            >
              {isRunning ? (
                <RefreshCw size={13} className="animate-spin" />
              ) : (
                <Play size={13} fill="currentColor" />
              )}
              Replay Flow
            </Button>
          </div>

          <div className="mt-6 rounded-2xl border border-white/5 bg-zinc-950/50 p-4 sm:p-5">
            <div className="mb-4 flex items-center justify-between text-xs font-medium text-slate-500 uppercase tracking-wider">
              <span>Pipeline progress</span>
              <span className="text-indigo-400 font-mono">{Math.round(progress)}%</span>
            </div>
            <div className="h-1.5 overflow-hidden rounded-full bg-white/5 border border-white/5">
              <motion.div
                initial={{ width: 0 }}
                animate={{ width: `${progress}%` }}
                transition={{ duration: 0.3 }}
                className="h-full rounded-full bg-gradient-to-r from-sky-400 via-indigo-500 to-purple-500"
              />
            </div>

            <div className="mt-6 relative space-y-4">
              {/* Central connection line overlay */}
              <div className="absolute left-6 top-3 bottom-3 w-0.5 bg-white/5 -z-10" />

              {pipelineStages.map((stage, index) => {
                const isActive = completedStages.includes(index);
                const isCurrent = completedStages[completedStages.length - 1] === index;

                return (
                  <motion.div
                    key={stage.name}
                    initial={{ opacity: 0, x: -8 }}
                    animate={{ opacity: 1, x: 0 }}
                    transition={{ duration: 0.3, delay: index * 0.05 }}
                    className={`flex items-start gap-4 rounded-xl border p-3.5 transition-all duration-300 ${
                      isCurrent
                        ? 'border-indigo-500/30 bg-indigo-500/5 shadow-[0_0_15px_rgba(99,102,241,0.06)]'
                        : isActive
                          ? 'border-white/5 bg-zinc-900/30 text-white'
                          : 'border-transparent bg-transparent text-slate-500'
                    }`}
                  >
                    <motion.div
                      animate={
                        isCurrent
                          ? { scale: [1, 1.1, 1], boxShadow: '0 0 10px rgba(99, 102, 241, 0.2)' }
                          : { scale: 1 }
                      }
                      transition={{ repeat: Infinity, duration: 1.5 }}
                      className={`flex h-6 w-6 shrink-0 items-center justify-center rounded-full text-xs font-semibold z-10 ${
                        isCurrent
                          ? 'bg-indigo-500 text-white'
                          : isActive
                            ? 'bg-indigo-500/20 text-indigo-300'
                            : 'bg-white/5 text-slate-600'
                      }`}
                    >
                      {isActive ? <CheckCircle2 size={13} className="text-indigo-400" /> : index + 1}
                    </motion.div>

                    <div className="space-y-0.5 flex-1 min-w-0">
                      <p className={`text-sm font-semibold tracking-tight ${isActive ? 'text-white' : 'text-slate-500'}`}>
                        {stage.name}
                      </p>
                      {isActive && (
                        <motion.p
                          initial={{ opacity: 0, height: 0 }}
                          animate={{ opacity: 1, height: 'auto' }}
                          className="text-xs text-slate-400 leading-relaxed truncate"
                        >
                          {stage.desc}
                        </motion.p>
                      )}
                    </div>

                    <div className="shrink-0">
                      {isCurrent ? (
                        <Badge variant="info" className="animate-pulse">Active</Badge>
                      ) : isActive ? (
                        <Badge variant="success">OK</Badge>
                      ) : (
                        <Badge variant="default">Idle</Badge>
                      )}
                    </div>
                  </motion.div>
                );
              })}
            </div>
          </div>
        </Card>

        <Card className="border border-white/5 bg-zinc-950/40 flex flex-col justify-between glow-hover">
          <div className="space-y-6">
            <div className="flex items-center gap-2.5 text-indigo-400 border-b border-white/5 pb-4">
              <ShieldCheck size={16} />
              <span className="text-xs font-bold uppercase tracking-[0.2em]">Transaction Telemetry</span>
            </div>

            <div className="space-y-4">
              {[
                { label: 'Transaction Hash', value: transactionSummary.hash, icon: <Lock size={13} />, isCode: true },
                { label: 'Target Service', value: transactionSummary.service, icon: <Cpu size={13} /> },
                { label: 'Authorized Provider', value: transactionSummary.provider, icon: <Wallet size={13} /> },
                { label: 'Execution Latency', value: transactionSummary.latency, icon: <TimerReset size={13} />, isGreen: true },
                { label: 'Payment Amount', value: transactionSummary.amount, icon: <CircleDollarSign size={13} />, isGold: true },
                { label: 'Confirmation Status', value: transactionSummary.status, icon: <Sparkles size={13} /> },
              ].map((item) => (
                <div
                  key={item.label}
                  className="rounded-xl border border-white/5 bg-zinc-950/50 p-4 space-y-1.5 transition duration-200 hover:border-white/10"
                >
                  <div className="flex items-center gap-2 text-slate-500 text-xs font-semibold">
                    {item.icon}
                    <span>{item.label}</span>
                  </div>
                  <p
                    className={`break-all text-sm tracking-tight ${
                      item.isCode
                        ? 'font-mono text-xs text-indigo-300'
                        : item.isGreen
                          ? 'font-semibold text-emerald-400'
                          : item.isGold
                            ? 'font-bold text-amber-400'
                            : 'font-medium text-white'
                    }`}
                  >
                    {item.value}
                  </p>
                </div>
              ))}
            </div>
          </div>

          <div className="mt-6 rounded-xl border border-emerald-500/20 bg-emerald-500/5 p-4 flex gap-3 items-start">
            <Activity size={16} className="text-emerald-400 shrink-0 mt-0.5 animate-pulse" />
            <p className="text-xs text-emerald-300/90 leading-relaxed font-medium">
              Autonomous flow confirmed instantly on Algorand Testnet. Capability token x402 generated, signed, and audited successfully.
            </p>
          </div>
        </Card>
      </div>
    </PageContainer>
  );
}
