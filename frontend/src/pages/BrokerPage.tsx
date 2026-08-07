import { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { ArrowRight, Bot, CheckCircle2, Sparkles, Wallet } from 'lucide-react';
import { Button } from '@/components/ui/Button';
import { Card } from '@/components/ui/Card';
import { PageContainer } from '@/components/layout/PageContainer';
import { Badge } from '@/components/ui/Badge';

const steps = [
  'Understanding intent prompt',
  'Searching capability registry',
  'Comparing active providers',
  'Checking integrity metrics',
  'Evaluating block latency',
  'Selecting optimal gateway',
  'Requesting payment gateway routing',
];

const defaultRecommendation = {
  provider: 'Flux OCR Network',
  price: '$0.12 / request',
  reason: 'Strongest verified performance metrics, 99.8% uptime rate, and competitive micro-pricing for OCR models.',
};

export function BrokerPage() {
  const [prompt, setPrompt] = useState('Find the cheapest OCR API with excellent reputation.');
  const [isRunning, setIsRunning] = useState(false);
  const [currentStep, setCurrentStep] = useState(-1);
  const [result, setResult] = useState<typeof defaultRecommendation | null>(null);

  const handleFindService = async () => {
    setIsRunning(true);
    setResult(null);
    setCurrentStep(-1);

    for (let index = 0; index < steps.length; index += 1) {
      setCurrentStep(index);
      await new Promise((resolve) => window.setTimeout(resolve, 800));
    }

    setResult(defaultRecommendation);
    setIsRunning(false);
  };

  return (
    <PageContainer title="AI Broker Router">
      <div className="grid gap-6 lg:grid-cols-[1.25fr_0.75fr]">
        <Card className="border border-white/5 bg-zinc-950/40 glow-hover">
          <div className="mb-5 flex items-start justify-between gap-3 border-b border-white/5 pb-4">
            <div>
              <h2 className="text-xl font-bold text-white tracking-tight">Request orchestration</h2>
              <p className="mt-1 text-sm leading-6 text-slate-400">
                Input capabilities requirements. The automated broker will parse intent and discover the best match.
              </p>
            </div>
            <Badge variant="info" className="border-indigo-500/25 bg-indigo-500/10 text-indigo-300">AI Broker</Badge>
          </div>

          <label className="block space-y-2">
            <span className="text-sm font-semibold text-slate-300">Intent prompt description</span>
            <textarea
              value={prompt}
              onChange={(event) => setPrompt(event.target.value)}
              rows={8}
              className="min-h-[200px] w-full rounded-2xl border border-white/10 bg-white/5 px-4 py-3.5 text-sm text-white outline-none placeholder:text-slate-500 focus:border-indigo-400/40 focus:bg-white/10 transition-all duration-200"
              placeholder="Describe what tasks you want to outsource..."
            />
          </label>

          <div className="mt-6 flex flex-wrap gap-3">
            <Button
              variant="primary"
              className="h-10 px-5 rounded-xl text-xs font-semibold"
              onClick={handleFindService}
              loading={isRunning}
            >
              Orchestrate Route
              <ArrowRight size={14} />
            </Button>
            <Button variant="secondary" className="h-10 px-5 rounded-xl text-xs font-semibold">
              Example Prompt
            </Button>
          </div>
        </Card>

        <Card className="border border-white/5 bg-zinc-950/40 glow-hover flex flex-col justify-between">
          <div>
            <div className="flex items-center gap-2.5 text-indigo-400 border-b border-white/5 pb-4">
              <Bot size={15} />
              <span className="text-xs font-bold uppercase tracking-[0.2em]">Broker Workflow</span>
            </div>

            <div className="mt-6 space-y-3">
              {steps.map((step, index) => {
                const active = currentStep === index && isRunning;
                const completed = index < currentStep || (!isRunning && result);

                return (
                  <motion.div
                    key={step}
                    initial={{ opacity: 0, x: 8 }}
                    animate={{ opacity: 1, x: 0 }}
                    className={`flex items-center gap-3 rounded-xl border px-4 py-3 text-xs transition-all duration-300 ${
                      completed || active
                        ? 'border-indigo-500/30 bg-indigo-500/5 text-white'
                        : 'border-white/5 bg-zinc-900/10 text-slate-500'
                    }`}
                  >
                    {completed ? (
                      <CheckCircle2 size={14} className="text-emerald-400 shrink-0" />
                    ) : (
                      <Sparkles size={14} className={active ? 'text-indigo-400 shrink-0 animate-pulse' : 'text-slate-600 shrink-0'} />
                    )}
                    <span className="font-medium truncate">{step}</span>
                  </motion.div>
                );
              })}
            </div>
          </div>

          <AnimatePresence mode="wait">
            {result && (
              <motion.div
                key="result"
                initial={{ opacity: 0, y: 12 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: 10 }}
                className="mt-6 rounded-2xl border border-emerald-500/25 bg-emerald-500/5 p-4.5 space-y-4"
              >
                <div className="flex items-center gap-2 text-emerald-400 text-xs font-semibold">
                  <Wallet size={14} />
                  <span className="uppercase tracking-wider">Optimal Route Selected</span>
                </div>
                <div className="space-y-3 text-xs">
                  <p className="text-lg font-bold text-white tracking-tight">{result.provider}</p>
                  <div className="rounded-xl border border-white/5 bg-zinc-900/30 p-3">
                    <p className="text-slate-400 font-semibold mb-0.5">Rate</p>
                    <p className="text-sm font-bold text-white">{result.price}</p>
                  </div>
                  <div className="rounded-xl border border-white/5 bg-zinc-900/30 p-3">
                    <p className="text-slate-400 font-semibold mb-0.5">Broker justification</p>
                    <p className="leading-relaxed text-slate-300 font-medium">{result.reason}</p>
                  </div>
                </div>
              </motion.div>
            )}
          </AnimatePresence>
        </Card>
      </div>
    </PageContainer>
  );
}
