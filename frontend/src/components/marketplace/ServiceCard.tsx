import { motion } from 'framer-motion';
import { ArrowRight, Star, Zap } from 'lucide-react';
import { Badge } from '@/components/ui/Badge';
import { Button } from '@/components/ui/Button';
import { Card } from '@/components/ui/Card';

interface ServiceCardProps {
  service: {
    id: string;
    name: string;
    description: string;
    provider: string;
    price: string;
    latency: string;
    rating: number;
    category: string;
    verified: boolean;
    recommended: boolean;
    trending: boolean;
    contractVerified: boolean;
    icon: React.ReactNode;
  };
}

export function ServiceCard({ service }: ServiceCardProps) {
  return (
    <motion.div whileHover={{ y: -4, scale: 1.01 }} transition={{ duration: 0.2 }}>
      <Card className="h-full border border-white/10 bg-slate-900/70">
        <div className="flex items-start justify-between gap-3">
          <div className="rounded-2xl border border-sky-400/20 bg-sky-500/10 p-3 text-sky-300">
            {service.icon}
          </div>
          <div className="flex flex-wrap justify-end gap-2">
            {service.recommended ? <Badge variant="info">AI Recommended</Badge> : null}
            {service.trending ? <Badge variant="warning">Trending</Badge> : null}
          </div>
        </div>

        <div className="mt-5 space-y-3">
          <div className="space-y-1">
            <h3 className="text-lg font-semibold text-white">{service.name}</h3>
            <p className="text-sm leading-6 text-slate-400">{service.description}</p>
          </div>

          <div className="flex flex-wrap gap-2">
            {service.verified ? <Badge variant="success">Verified</Badge> : null}
            {service.contractVerified ? <Badge variant="default">Smart Contract Verified</Badge> : null}
          </div>

          <div className="grid gap-3 rounded-2xl border border-white/10 bg-slate-950/40 p-3 text-sm text-slate-300">
            <div className="flex items-center justify-between">
              <span className="text-slate-400">Provider</span>
              <span className="font-medium text-white">{service.provider}</span>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-slate-400">Price</span>
              <span className="font-medium text-white">{service.price}</span>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-slate-400">Latency</span>
              <span className="font-medium text-white">{service.latency}</span>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-slate-400">Rating</span>
              <span className="flex items-center gap-1 font-medium text-amber-300">
                <Star size={14} fill="currentColor" />
                {service.rating.toFixed(1)}
              </span>
            </div>
          </div>
        </div>

        <div className="mt-5 flex items-center justify-between">
          <div className="flex items-center gap-2 text-sm text-slate-400">
            <Zap size={14} className="text-sky-300" />
            <span>Instant invocation</span>
          </div>
          <Button variant="primary" size="sm">
            Invoke
            <ArrowRight size={14} />
          </Button>
        </div>
      </Card>
    </motion.div>
  );
}
