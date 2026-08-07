import { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import { Award, CheckCircle2, CircleDollarSign, ShieldCheck, Sparkles, Star, TrendingUp } from 'lucide-react';
import { Badge } from '@/components/ui/Badge';
import { Card } from '@/components/ui/Card';
import { agentApi } from '@/services/agentApi';
import type { ProviderSummary } from '@/types/api';

const accentMap = [
  'from-indigo-500/5 via-zinc-950/40 to-purple-500/5',
  'from-emerald-500/5 via-zinc-950/40 to-sky-500/5',
  'from-amber-500/5 via-zinc-950/40 to-orange-500/5',
];

export function ProvidersPage() {
  const [providers, setProviders] = useState<ProviderSummary[]>([]);

  useEffect(() => {
    const loadProviders = async () => {
      try {
        const data = await agentApi.getProviders();
        setProviders(data);
      } catch (error) {
        console.error('Failed to load providers', error);
      }
    };

    loadProviders();
  }, []);

  return (
    <div className="space-y-6 pb-8">
      {/* Hero section */}
      <motion.section
        initial={{ opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.25 }}
        className="overflow-hidden rounded-[32px] border border-white/5 bg-gradient-to-br from-zinc-950 via-zinc-950 to-zinc-900 p-6 shadow-2xl sm:p-8"
      >
        <div className="flex flex-col gap-6 lg:flex-row lg:items-end lg:justify-between">
          <div className="max-w-2xl space-y-3">
            <Badge variant="info" className="w-fit border-indigo-500/25 bg-indigo-500/10 text-indigo-300">
              <Sparkles size={13} className="mr-1.5" />
              Provider Registry
            </Badge>
            <h1 className="text-3xl font-bold tracking-tight text-white">
              Trusted providers ranked by performance.
            </h1>
            <p className="text-sm text-slate-400 leading-relaxed">
              Real-time directory audit showing completed calls, revenue finalization, capability verification status, and reputation metrics.
            </p>
          </div>

          <div className="rounded-2xl border border-emerald-500/25 bg-emerald-500/5 px-4 py-2.5 text-xs text-emerald-300 font-semibold shrink-0">
            <div className="flex items-center gap-1.5">
              <TrendingUp size={14} className="text-emerald-400 animate-pulse" />
              Top performance index +14%
            </div>
          </div>
        </div>
      </motion.section>

      {/* Leaderboard Cards */}
      <div className="space-y-4">
        {providers.map((provider, index) => (
          <motion.div
            key={provider.id}
            initial={{ opacity: 0, y: 14 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.06 * index, duration: 0.25 }}
          >
            <Card className={`overflow-hidden border border-white/5 bg-gradient-to-br ${accentMap[index % accentMap.length]} glow-hover p-6`}>
              <div className="flex flex-col gap-6 lg:flex-row lg:items-center lg:justify-between">
                <div className="flex items-center gap-4 flex-1">
                  <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-xl bg-gradient-to-br from-indigo-500/20 to-purple-500/20 text-base font-bold text-white tracking-tight">
                    {provider.name.charAt(0)}
                  </div>
                  <div className="space-y-1.5 min-w-0">
                    <div className="flex items-center gap-2">
                      <h2 className="text-base font-bold text-white tracking-tight truncate">{provider.name}</h2>
                      {index === 0 ? <Award size={14} className="text-amber-400 shrink-0" /> : null}
                    </div>
                    <div className="flex flex-wrap gap-1.5">
                      {provider.badges.map((tag) => (
                        <Badge key={tag} variant="default" className="border-white/5 bg-white/5 text-[10px] text-slate-300">
                          {tag}
                        </Badge>
                      ))}
                    </div>
                  </div>
                </div>

                {/* Telemetries Grid */}
                <div className="grid gap-3 grid-cols-2 sm:grid-cols-4 shrink-0">
                  <div className="rounded-xl border border-white/5 bg-zinc-950/60 p-3 min-w-[110px] hover:border-white/10 transition">
                    <p className="text-[10px] font-semibold text-slate-500 uppercase tracking-wider">Rating</p>
                    <div className="mt-1.5 flex items-center gap-1 text-amber-400">
                      <Star size={12} fill="currentColor" />
                      <span className="text-xs font-bold text-white">{provider.rating.toFixed(1)}</span>
                    </div>
                  </div>
                  <div className="rounded-xl border border-white/5 bg-zinc-950/60 p-3 min-w-[110px] hover:border-white/10 transition">
                    <p className="text-[10px] font-semibold text-slate-500 uppercase tracking-wider">Trust Score</p>
                    <p className="mt-1.5 text-xs font-bold text-white">{provider.trustScore}/100</p>
                  </div>
                  <div className="rounded-xl border border-white/5 bg-zinc-950/60 p-3 min-w-[110px] hover:border-white/10 transition">
                    <p className="text-[10px] font-semibold text-slate-500 uppercase tracking-wider">Completed calls</p>
                    <p className="mt-1.5 text-xs font-bold text-white">{provider.completedCalls.toLocaleString()}</p>
                  </div>
                  <div className="rounded-xl border border-white/5 bg-zinc-950/60 p-3 min-w-[110px] hover:border-white/10 transition">
                    <p className="text-[10px] font-semibold text-slate-500 uppercase tracking-wider">Revenue</p>
                    <p className="mt-1.5 text-xs font-bold text-white">${provider.revenue.toLocaleString()}</p>
                  </div>
                </div>
              </div>

              {/* Status indicators */}
              <div className="mt-5 flex flex-col gap-3 border-t border-white/5 pt-4 sm:flex-row sm:items-center sm:justify-between text-xs font-medium text-slate-400">
                <div className="flex items-center gap-2">
                  <ShieldCheck size={14} className="text-emerald-400" />
                  <span>Audit Verification: {provider.verification}</span>
                </div>
                <div className="flex items-center gap-2">
                  <CheckCircle2 size={14} className="text-indigo-400" />
                  <span>Latency Grade: High Reliability</span>
                </div>
                <div className="flex items-center gap-2">
                  <CircleDollarSign size={14} className="text-purple-400" />
                  <span>Settlement Status: Stable</span>
                </div>
              </div>
            </Card>
          </motion.div>
        ))}
      </div>
    </div>
  );
}
