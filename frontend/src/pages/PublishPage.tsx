import { useState } from 'react';
import { motion } from 'framer-motion';
import { CheckCircle2, Rocket, Sparkles } from 'lucide-react';
import { Button } from '@/components/ui/Button';
import { Card } from '@/components/ui/Card';
import { PageContainer } from '@/components/layout/PageContainer';
import { FormField } from '@/components/forms/FormField';
import { Input } from '@/components/ui/Input';
import { TextArea } from '@/components/forms/TextArea';
import { SelectInput } from '@/components/forms/SelectInput';
import { TagInput } from '@/components/forms/TagInput';
import { Badge } from '@/components/ui/Badge';

const steps = ['Registering capability schema...', 'Deploying smart contract block...', 'Indexing endpoint routing...'];

export function PublishPage() {
  const [form, setForm] = useState({
    name: '',
    description: '',
    endpoint: '',
    category: 'Agents',
    price: '',
    latency: '',
    tags: [] as string[],
  });
  const [isPublishing, setIsPublishing] = useState(false);
  const [currentStep, setCurrentStep] = useState(0);
  const [isComplete, setIsComplete] = useState(false);

  const handlePublish = async () => {
    setIsPublishing(true);
    setIsComplete(false);
    setCurrentStep(0);

    for (let index = 0; index < steps.length; index += 1) {
      setCurrentStep(index);
      await new Promise((resolve) => window.setTimeout(resolve, 900));
    }

    setIsComplete(true);
    setIsPublishing(false);
  };

  return (
    <PageContainer title="Publish Service">
      <div className="grid gap-6 lg:grid-cols-[1.25fr_0.75fr]">
        <Card className="border border-white/5 bg-zinc-950/40 glow-hover">
          <div className="mb-6 flex items-start justify-between gap-3 border-b border-white/5 pb-4">
            <div>
              <h2 className="text-xl font-bold text-white tracking-tight">Deploy your capability</h2>
              <p className="mt-1 text-sm leading-6 text-slate-400">
                Register endpoint, metadata, pricing, and latency parameters to list on the registry.
              </p>
            </div>
            <Badge variant="info" className="border-indigo-500/25 bg-indigo-500/10 text-indigo-300">Mock API</Badge>
          </div>

          <div className="grid gap-4 md:grid-cols-2">
            <FormField label="Service Name">
              <Input
                value={form.name}
                onChange={(event) => setForm({ ...form, name: event.target.value })}
                placeholder="Autonomous OCR Broker"
                className="h-10 rounded-xl"
              />
            </FormField>

            <FormField label="Category">
              <SelectInput
                value={form.category}
                onChange={(event) => setForm({ ...form, category: event.target.value })}
                className="h-10 rounded-xl text-slate-300"
                options={[
                  { label: 'Agents', value: 'Agents' },
                  { label: 'Payments', value: 'Payments' },
                  { label: 'Infra', value: 'Infra' },
                  { label: 'Security', value: 'Security' },
                ]}
              />
            </FormField>

            <FormField label="Description" className="md:col-span-2">
              <TextArea
                value={form.description}
                onChange={(event) => setForm({ ...form, description: event.target.value })}
                placeholder="Describe capability inputs, outputs, and pricing details."
                className="rounded-xl"
              />
            </FormField>

            <FormField label="Endpoint">
              <Input
                value={form.endpoint}
                onChange={(event) => setForm({ ...form, endpoint: event.target.value })}
                placeholder="https://agenthub.ai/api/ocr"
                className="h-10 rounded-xl"
              />
            </FormField>

            <FormField label="Price">
              <Input
                value={form.price}
                onChange={(event) => setForm({ ...form, price: event.target.value })}
                placeholder="0.25 ALGO"
                className="h-10 rounded-xl"
              />
            </FormField>

            <FormField label="Estimated Latency">
              <Input
                value={form.latency}
                onChange={(event) => setForm({ ...form, latency: event.target.value })}
                placeholder="120ms"
                className="h-10 rounded-xl"
              />
            </FormField>

            <FormField label="Tags" className="md:col-span-2">
              <TagInput
                value={form.tags}
                onChange={(tags) => setForm({ ...form, tags })}
                placeholder="Add tag"
              />
            </FormField>
          </div>

          <div className="mt-6 flex flex-wrap gap-3">
            <Button
              variant="primary"
              className="h-10 px-5 rounded-xl text-xs font-semibold"
              onClick={handlePublish}
              loading={isPublishing}
            >
              Publish Service
            </Button>
            <Button variant="secondary" className="h-10 px-5 rounded-xl text-xs font-semibold">
              Save Draft
            </Button>
          </div>
        </Card>

        <Card className="border border-white/5 bg-zinc-950/40 glow-hover flex flex-col justify-between">
          <div className="space-y-6">
            <div className="flex items-center gap-2.5 text-indigo-400 border-b border-white/5 pb-4">
              <Rocket size={15} />
              <span className="text-xs font-bold uppercase tracking-[0.2em]">Deploy Pipeline</span>
            </div>
            <div className="space-y-4">
              {steps.map((step, index) => {
                const active = currentStep === index && isPublishing;
                const complete = index < currentStep || isComplete;
                return (
                  <motion.div
                    key={step}
                    initial={{ opacity: 0, x: 8 }}
                    animate={{ opacity: 1, x: 0 }}
                    className={`flex items-center gap-3 rounded-xl border p-3.5 text-xs transition-all duration-300 ${
                      complete || active
                        ? 'border-indigo-500/30 bg-indigo-500/5 text-white'
                        : 'border-white/5 bg-zinc-900/10 text-slate-500'
                    }`}
                  >
                    {complete && !isPublishing ? (
                      <CheckCircle2 size={15} className="text-emerald-400 shrink-0" />
                    ) : (
                      <Sparkles size={15} className={active ? 'text-indigo-400 shrink-0 animate-pulse' : 'text-slate-600 shrink-0'} />
                    )}
                    <span className="font-medium truncate">{step}</span>
                  </motion.div>
                );
              })}
            </div>
          </div>

          {isComplete && (
            <motion.div
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              className="mt-6 rounded-xl border border-emerald-500/25 bg-emerald-500/5 p-4 text-emerald-300 text-xs font-semibold flex items-center gap-2"
            >
              <CheckCircle2 size={14} className="text-emerald-400 shrink-0" />
              Published successfully to registry.
            </motion.div>
          )}
        </Card>
      </div>
    </PageContainer>
  );
}
