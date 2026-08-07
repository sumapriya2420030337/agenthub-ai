import { ArrowRight, Sparkles } from 'lucide-react';
import { Badge } from '@/components/ui/Badge';
import { Button } from '@/components/ui/Button';
import { Card } from '@/components/ui/Card';
import { PageContainer } from '@/components/layout/PageContainer';

interface PagePlaceholderProps {
  title: string;
  description: string;
  eyebrow?: string;
}

export function PagePlaceholder({ title, description, eyebrow = 'Coming soon' }: PagePlaceholderProps) {
  return (
    <PageContainer title={title}>
      <Card className="overflow-hidden border border-sky-400/20 bg-gradient-to-br from-slate-900/80 via-slate-900/60 to-violet-950/60">
        <div className="flex flex-col gap-8 lg:flex-row lg:items-center lg:justify-between">
          <div className="max-w-2xl space-y-4">
            <Badge variant="info">{eyebrow}</Badge>
            <div className="space-y-2">
              <h3 className="text-3xl font-semibold text-white">{title}</h3>
              <p className="max-w-xl text-base leading-7 text-slate-400">{description}</p>
            </div>
            <div className="flex flex-wrap gap-3">
              <Button variant="primary">
                Explore experience
                <ArrowRight size={16} />
              </Button>
              <Button variant="secondary">Preview workflow</Button>
            </div>
          </div>

          <div className="rounded-[28px] border border-white/10 bg-white/10 p-6 backdrop-blur">
            <div className="flex items-center gap-3 rounded-2xl border border-sky-400/20 bg-sky-500/10 px-4 py-3 text-sky-300">
              <Sparkles size={18} />
              <span className="text-sm font-medium">Modern placeholder shell</span>
            </div>
            <div className="mt-4 grid gap-3 sm:grid-cols-2">
              {['Agent orchestration', 'Live commerce signals', 'Smart routing', 'Secure delivery'].map((item) => (
                <div key={item} className="rounded-2xl border border-white/10 bg-slate-950/50 px-3 py-2 text-sm text-slate-300">
                  {item}
                </div>
              ))}
            </div>
          </div>
        </div>
      </Card>
    </PageContainer>
  );
}
