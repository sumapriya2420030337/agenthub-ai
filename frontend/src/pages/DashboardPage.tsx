import { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import {
  Activity,
  ArrowUpRight,
  BadgeCheck,
  CircleDollarSign,
  Cpu,
  Globe2,
  Radio,
  ShieldCheck,
  Sparkles,
  TrendingUp,
  Wallet,
  Zap,
  Server,
  FileCode2,
} from 'lucide-react';
import { Badge } from '@/components/ui/Badge';
import { Card } from '@/components/ui/Card';
import { agentApi } from '@/services/agentApi';
import type { AnalyticsSummary } from '@/types/api';

const activityFeed = [
  { label: 'Broker accepted route', detail: 'AegisPay • 12.4s', tag: 'Route matched' },
  { label: 'Wallet signature confirmed', detail: 'ALGO • 2 signatures', tag: 'Settlement' },
  { label: 'Provider reported capacity', detail: 'Northwind AI • 91%', tag: 'Health' },
  { label: 'x402 token refreshed', detail: 'Capability lease renewed', tag: 'Security' },
];

const recentActivity = [
  'Autonomous flow completed for FinOps Copilot',
  'Merchant reward pool topped up by 1,200 ALGO',
  'Four new providers joined the relay ring',
];

function MiniBars() {
  const bars = [36, 58, 61, 43, 74, 68, 82];

  return (
    <div className="mt-4 flex h-14 items-end gap-1.5">
      {bars.map((height, index) => (
        <div
          key={`${height}-${index}`}
          className="flex-1 rounded-t-lg bg-gradient-to-t from-indigo-500 to-purple-500"
          style={{ height: `${height}%` }}
        />
      ))}
    </div>
  );
}

function MiniTrend() {
  const points = [16, 28, 24, 40, 38, 54, 66];

  return (
    <div className="mt-4 flex h-14 items-end gap-1">
      {points.map((point, index) => (
        <div
          key={`${point}-${index}`}
          className="flex-1 rounded-t-lg bg-zinc-800 hover:bg-zinc-700 transition-colors"
          style={{ height: `${point}%` }}
        />
      ))}
    </div>
  );
}

export function DashboardPage() {
  const [analytics, setAnalytics] = useState<AnalyticsSummary | null>(null);

  useEffect(() => {
    const loadAnalytics = async () => {
      try {
        const data = await agentApi.getAnalytics();
        setAnalytics(data);
      } catch (error) {
        console.error('Failed to load analytics', error);
      }
    };

    loadAnalytics();
  }, []);

  if (!analytics) {
    return (
      <div className="flex h-[40vh] items-center justify-center">
        <Activity className="h-6 w-6 animate-spin text-indigo-400" />
      </div>
    );
  }

  const networkStatuses = [
    { label: 'Algorand Status', value: 'Online', desc: 'Consensus healthy • 2.3s block time', icon: Cpu, tone: 'success' },
    { label: 'x402 Status', value: 'Protected', desc: 'Capability tokens verified', icon: ShieldCheck, tone: 'info' },
    { label: 'Wallet Status', value: 'Synced', desc: 'Balance 8,420 ALGO', icon: Wallet, tone: 'success' },
  ];

  const statMetrics = [
    { title: 'Services Registered', value: '128', delta: '+14% this week', icon: Globe2 },
    { title: 'Active Providers', value: '42 Online', delta: 'Nominal relay list', icon: Server },
    { title: 'Success Rate', value: '99.8%', delta: '0.02% error margin', icon: BadgeCheck },
    { title: 'Marketplace Health', value: '92%', delta: 'High liquidity band', icon: TrendingUp },
    { title: 'Revenue', value: '$3.8M', delta: '+18% vol expansion', icon: CircleDollarSign },
  ];

  return (
    <div className="space-y-6 pb-8">
      {/* Overview Hero Panel */}
      <motion.section
        initial={{ opacity: 0, y: 12 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.3 }}
        className="overflow-hidden rounded-[32px] border border-white/5 bg-gradient-to-br from-zinc-950 via-zinc-950 to-zinc-900 p-6 shadow-2xl sm:p-8"
      >
        <div className="flex flex-col gap-6 lg:flex-row lg:items-center lg:justify-between">
          <div className="max-w-2xl space-y-2.5">
            <Badge variant="info" className="w-fit border-indigo-500/25 bg-indigo-500/10 text-indigo-300">
              <Sparkles size={13} className="mr-1.5" />
              Mission Control Telemetry
            </Badge>
            <h1 className="text-2xl font-bold tracking-tight text-white sm:text-3xl">
              Orbital telemetry for autonomous commerce loops.
            </h1>
            <p className="text-sm text-slate-400 leading-relaxed">
              Real-time monitoring of agent-matching, HTTP 402 billing negotiations, smart contracts, and settlement pipelines.
            </p>
          </div>

          <div className="rounded-2xl border border-emerald-500/25 bg-emerald-500/5 px-4 py-3 text-sm text-emerald-300 shadow-[0_0_15px_rgba(16,185,129,0.04)] shrink-0">
            <div className="flex items-center gap-2 font-semibold">
              <Radio size={14} className="text-emerald-400 animate-pulse" />
              System Status: {analytics.systemStatus}
            </div>
            <p className="mt-1 text-[10px] uppercase tracking-[0.15em] text-emerald-400/70 font-medium">
              Consensus synced • 42ms relay latency
            </p>
          </div>
        </div>

        {/* Network status badges */}
        <div className="mt-8 grid gap-4 sm:grid-cols-3">
          {networkStatuses.map(({ label, value, desc, icon: Icon, tone }) => (
            <Card key={label} className="border border-white/5 bg-zinc-900/15 p-4.5 flex gap-4 items-start glow-hover">
              <div className="rounded-xl border border-white/5 bg-zinc-950 p-2.5 text-indigo-400">
                <Icon size={16} />
              </div>
              <div className="space-y-0.5">
                <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider">{label}</p>
                <div className="flex items-center gap-2">
                  <p className="text-base font-semibold text-white">{value}</p>
                  <span className={`inline-block h-1.5 w-1.5 rounded-full ${tone === 'success' ? 'bg-emerald-400 animate-pulse' : 'bg-indigo-400'}`} />
                </div>
                <p className="text-[11px] text-slate-400">{desc}</p>
              </div>
            </Card>
          ))}
        </div>
      </motion.section>

      {/* KPI Stats Grid */}
      <section className="grid gap-4 sm:grid-cols-2 lg:grid-cols-5">
        {statMetrics.map(({ title, value, delta, icon: Icon }, index) => (
          <motion.div
            key={title}
            initial={{ opacity: 0, y: 8 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.05 * index }}
          >
            <Card className="h-full border border-white/5 bg-zinc-950/40 p-4.5 glow-hover flex flex-col justify-between">
              <div className="flex items-center justify-between gap-2 border-b border-white/5 pb-3">
                <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider truncate">{title}</p>
                <div className="rounded-lg border border-white/5 bg-zinc-900 p-1.5 text-indigo-400">
                  <Icon size={14} />
                </div>
              </div>
              <div className="mt-4 space-y-1">
                <p className="text-xl font-bold text-white tracking-tight">{value}</p>
                <p className="text-[11px] font-medium text-emerald-400 flex items-center gap-1">
                  <ArrowUpRight size={10} />
                  {delta}
                </p>
              </div>
            </Card>
          </motion.div>
        ))}
      </section>

      {/* Lists & Charts */}
      <section className="grid gap-6 xl:grid-cols-[1.1fr_0.9fr]">
        <Card className="border border-white/5 bg-zinc-950/40 glow-hover">
          <div className="flex items-center justify-between border-b border-white/5 pb-4">
            <div>
              <p className="text-xs font-bold uppercase tracking-[0.2em] text-indigo-400">Live Activity Feed</p>
              <h2 className="mt-1 text-lg font-bold text-white tracking-tight">Mission events in real time</h2>
            </div>
            <Badge variant="success" className="border-emerald-500/25 bg-emerald-500/10 text-emerald-300">24 active events</Badge>
          </div>

          <div className="mt-5 space-y-3">
            {activityFeed.map((item) => (
              <div
                key={item.label}
                className="flex items-center justify-between gap-4 rounded-xl border border-white/5 bg-zinc-950/50 p-4 hover:border-white/10 transition"
              >
                <div className="space-y-0.5">
                  <p className="text-sm font-semibold text-white tracking-tight">{item.label}</p>
                  <p className="text-xs text-slate-400">{item.detail}</p>
                </div>
                <Badge variant="info" className="border-indigo-500/25 bg-indigo-500/10 text-indigo-300">{item.tag}</Badge>
              </div>
            ))}
          </div>
        </Card>

        <div className="space-y-6">
          <Card className="border border-white/5 bg-zinc-950/40 glow-hover">
            <div className="flex items-center justify-between border-b border-white/5 pb-4">
              <div>
                <p className="text-xs font-bold uppercase tracking-[0.2em] text-slate-500">Command Notes</p>
                <h3 className="mt-1 text-base font-bold text-white tracking-tight">Recent Transactions</h3>
              </div>
              <Badge variant="default">Mock Ledger</Badge>
            </div>
            <ul className="mt-4 space-y-2.5 text-xs">
              {recentActivity.map((item) => (
                <li
                  key={item}
                  className="rounded-xl border border-white/5 bg-zinc-950/50 px-3.5 py-3 text-slate-300 font-medium hover:border-white/10 transition flex items-center gap-2.5"
                >
                  <Zap size={12} className="text-indigo-400 shrink-0" />
                  {item}
                </li>
              ))}
            </ul>
          </Card>

          <Card className="border border-white/5 bg-zinc-950/40 glow-hover">
            <div className="flex items-center justify-between border-b border-white/5 pb-4">
              <div>
                <p className="text-xs font-bold uppercase tracking-[0.2em] text-slate-500">Analytics</p>
                <h3 className="mt-1 text-base font-bold text-white tracking-tight">Telemetry charts</h3>
              </div>
              <Badge variant="warning" className="border-amber-500/25 bg-amber-500/10 text-amber-300">+12% pulse</Badge>
            </div>

            <div className="grid gap-4 sm:grid-cols-2">
              <div className="rounded-xl border border-white/5 bg-zinc-950/50 p-4">
                <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider">Demand pulse</p>
                <MiniBars />
              </div>
              <div className="rounded-xl border border-white/5 bg-zinc-950/50 p-4">
                <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider">Settlement velocity</p>
                <MiniTrend />
              </div>
            </div>
          </Card>
        </div>
      </section>
    </div>
  );
}
