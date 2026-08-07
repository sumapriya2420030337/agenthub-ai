import { useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import {
  ArrowRight,
  Bot,
  Blocks,
  BrainCircuit,
  CircleDollarSign,
  Cpu,
  Layers3,
  ShieldCheck,
  Sparkles,
  Zap,
} from 'lucide-react';
import { Button } from '@/components/ui/Button';
import { Card } from '@/components/ui/Card';
import { Badge } from '@/components/ui/Badge';
import { SectionTitle } from '@/components/ui/SectionTitle';
import { Footer } from '@/components/layout/Footer';
import { useDemoMode } from '@/context/DemoModeContext';

const stats = [
  { label: 'Services', value: '128+', icon: <Bot size={16} /> },
  { label: 'Providers', value: '42', icon: <Layers3 size={16} /> },
  { label: 'Transactions', value: '9.8K', icon: <ShieldCheck size={16} /> },
  { label: 'ALGO Volume', value: '$4.2M', icon: <CircleDollarSign size={16} /> },
];

const features = [
  {
    title: 'Autonomous Orchestration',
    description: 'Agents discover, negotiate capabilities, and execute payment loops without human interaction.',
    icon: BrainCircuit,
  },
  {
    title: 'Instant Settlement',
    description: 'Payments flow on Algorand blockchain rails with microsecond latency and absolute finality.',
    icon: Zap,
  },
  {
    title: 'x402 Capability Access',
    description: 'Capability tokens protect endpoint routes, enabling audited, permissioned commerce gates.',
    icon: ShieldCheck,
  },
];

const architecture = [
  'Agent discovery registry layer',
  'HTTP 402 payment negotiation gateway',
  'Provider reputation & governance registry',
  'Real-time transaction observability',
];

const workflow = [
  'Discover target capabilities',
  'Negotiate HTTP 402 paywall terms',
  'Sign & settle on-chain block',
  'Trigger provider capability gate',
];

const techStack = ['Algorand', 'x402 Protocol', 'React', 'Tailwind CSS', 'Framer Motion', 'Zustand'];

export function HomePage() {
  const navigate = useNavigate();
  const { startDemo } = useDemoMode();

  return (
    <div className="space-y-8 pb-8">
      {/* Hero Section */}
      <section className="overflow-hidden rounded-[32px] border border-white/5 bg-gradient-to-br from-zinc-950 via-zinc-950 to-zinc-900 p-6 shadow-2xl sm:p-8 lg:p-10 glow-hover">
        <div className="grid gap-8 lg:grid-cols-[1.25fr_0.75fr] lg:items-center">
          <motion.div
            initial={{ opacity: 0, y: 16 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.3 }}
            className="space-y-6"
          >
            <Badge variant="info" className="w-fit border-indigo-500/25 bg-indigo-500/10 text-indigo-300">
              <Sparkles size={13} className="mr-1.5 animate-pulse" />
              Autonomous AI Commerce OS
            </Badge>
            <div className="space-y-4">
              <h1 className="text-4xl font-bold tracking-tight text-white sm:text-5xl lg:text-6xl leading-[1.1]">
                Autonomous <span className="text-transparent bg-clip-text bg-gradient-to-r from-sky-400 via-indigo-400 to-purple-400">AI Commerce</span>
              </h1>
              <p className="max-w-xl text-base leading-relaxed text-slate-400">
                Powered by Algorand and the x402 protocol, AgentHub AI enables software agents to discover, negotiate, and purchase capabilities instantly.
              </p>
            </div>
            <div className="flex flex-wrap gap-3">
              <Button variant="primary" size="lg" className="rounded-xl" onClick={() => navigate('/marketplace')}>
                Launch Marketplace
                <ArrowRight size={16} />
              </Button>
              <Button variant="secondary" size="lg" className="rounded-xl" onClick={startDemo}>
                Run Presentation
              </Button>
            </div>
          </motion.div>

          <motion.div
            initial={{ opacity: 0, scale: 0.98 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ duration: 0.35 }}
            className="rounded-[28px] border border-indigo-500/20 bg-gradient-to-br from-indigo-500/5 via-zinc-950/70 to-purple-500/5 p-4 sm:p-6"
          >
            <div className="mb-4 flex items-center justify-between">
              <div>
                <p className="text-[10px] uppercase tracking-wider text-slate-500 font-semibold">Observability</p>
                <p className="text-sm font-bold text-white">Live pulse telemetry</p>
              </div>
              <div className="rounded-full border border-emerald-500/25 bg-emerald-500/10 px-2.5 py-0.5 text-xs text-emerald-400 font-medium animate-pulse">
                Online
              </div>
            </div>
            <div className="grid gap-3 sm:grid-cols-2">
              {stats.map(({ label, value, icon }) => (
                <div key={label} className="rounded-xl border border-white/5 bg-zinc-900/40 p-4 transition hover:border-white/10">
                  <div className="mb-2 flex h-8 w-8 items-center justify-center rounded-lg bg-indigo-500/10 text-indigo-400">
                    {icon}
                  </div>
                  <p className="text-xl font-bold text-white tracking-tight">{value}</p>
                  <p className="text-xs text-slate-500 font-medium">{label}</p>
                </div>
              ))}
            </div>
          </motion.div>
        </div>
      </section>

      {/* Core Features */}
      <section className="grid gap-4 md:grid-cols-3">
        {features.map(({ title, description, icon: Icon }, index) => (
          <motion.div
            key={title}
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.05 * index }}
          >
            <Card className="h-full border border-white/5 bg-zinc-950/40 glow-hover">
              <div className="mb-4 inline-flex rounded-xl border border-white/5 bg-zinc-900 p-2 text-indigo-400">
                <Icon size={16} />
              </div>
              <h3 className="mb-2 text-base font-bold text-white tracking-tight">{title}</h3>
              <p className="text-xs leading-relaxed text-slate-400">{description}</p>
            </Card>
          </motion.div>
        ))}
      </section>

      {/* Workflow & Architecture */}
      <section className="grid gap-6 lg:grid-cols-2">
        <Card className="border border-white/5 bg-zinc-950/40 glow-hover">
          <SectionTitle title="Architecture Protocol Stack" description="Modular layers designed for decentralized capability transactions." />
          <div className="mt-5 grid gap-2.5">
            {architecture.map((item) => (
              <div key={item} className="flex items-center gap-3 rounded-xl border border-white/5 bg-zinc-900/20 px-4 py-3 text-xs font-medium text-slate-300">
                <Blocks size={14} className="text-indigo-400 shrink-0" />
                {item}
              </div>
            ))}
          </div>
        </Card>

        <Card className="border border-white/5 bg-zinc-950/40 glow-hover">
          <SectionTitle title="Execution Sequence" description="Flow diagram of a single machine-to-machine exchange." />
          <div className="mt-5 space-y-2.5">
            {workflow.map((step, index) => (
              <div key={step} className="flex items-center gap-3 rounded-xl border border-white/5 bg-zinc-900/20 px-4 py-2.5 text-xs font-medium text-slate-300">
                <div className="flex h-6 w-6 items-center justify-center rounded-full bg-gradient-to-br from-indigo-500/20 to-purple-500/20 text-[10px] font-semibold text-indigo-400">
                  {index + 1}
                </div>
                {step}
              </div>
            ))}
          </div>
        </Card>
      </section>

      {/* Tech Stack & Design OS */}
      <section className="grid gap-6 lg:grid-cols-[0.9fr_1.1fr]">
        <Card className="border border-white/5 bg-zinc-950/40 glow-hover">
          <SectionTitle title="Supported Networks & Tools" description="Optimized integration pipelines ready out of the box." />
          <div className="mt-5 flex flex-wrap gap-2">
            {techStack.map((item) => (
              <Badge key={item} variant="default" className="border-white/5 bg-white/5 text-slate-300 text-xs px-2.5 py-1">
                {item}
              </Badge>
            ))}
          </div>
        </Card>

        <Card className="border border-indigo-500/10 bg-gradient-to-br from-indigo-500/5 via-zinc-950/70 to-purple-500/5 glow-hover flex flex-col justify-between p-6">
          <div className="flex items-center gap-2.5 text-indigo-400">
            <Cpu size={16} />
            <span className="text-[10px] font-bold uppercase tracking-[0.25em]">Autonomous AI OS Layer</span>
          </div>
          <div className="mt-4 space-y-2 text-xs leading-relaxed text-slate-400 font-medium">
            <p>Every transaction is micro-settled using the HTTP 402 Standard, providing machine-readable paywall responses, cryptographic signatures, and instant audit trails.</p>
            <p>Designed for frictionless integration in agent swarms, automated data extraction tools, and micro-payment APIs.</p>
          </div>
        </Card>
      </section>

      {/* CTA Run Demo */}
      <motion.section
        initial={{ opacity: 0, y: 12 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.15 }}
        className="rounded-[32px] border border-white/5 bg-gradient-to-br from-indigo-500/10 via-zinc-950/60 to-purple-500/10 p-6 sm:p-8"
      >
        <div className="flex flex-col gap-6 lg:flex-row lg:items-center lg:justify-between">
          <div>
            <p className="text-[10px] font-bold uppercase tracking-[0.25em] text-indigo-400">Run presentation</p>
            <h2 className="mt-1 text-2xl font-bold tracking-tight text-white leading-tight">Ready to see autonomous commerce in action?</h2>
          </div>
          <div className="flex flex-wrap gap-3 shrink-0">
            <Button variant="primary" className="rounded-xl h-10 px-5 text-xs font-semibold" onClick={() => navigate('/marketplace')}>Launch Marketplace</Button>
            <Button variant="secondary" className="rounded-xl h-10 px-5 text-xs font-semibold" onClick={startDemo}>Run Demo Flow</Button>
          </div>
        </div>
      </motion.section>

      <Footer />
    </div>
  );
}
