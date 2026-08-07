import { useEffect, useMemo, useState } from 'react';
import { Bot, BrainCircuit, Cpu, ShieldCheck, Wallet, Zap } from 'lucide-react';
import { CategoryFilter } from '@/components/marketplace/CategoryFilter';
import { SearchInput } from '@/components/ui/SearchInput';
import { ServiceCard } from '@/components/marketplace/ServiceCard';
import { SkeletonLoading } from '@/components/marketplace/SkeletonLoading';
import { SortDropdown } from '@/components/marketplace/SortDropdown';
import { Badge } from '@/components/ui/Badge';
import { Button } from '@/components/ui/Button';
import { Card } from '@/components/ui/Card';
import { PageContainer } from '@/components/layout/PageContainer';
import { SectionTitle } from '@/components/ui/SectionTitle';
import { agentApi } from '@/services/agentApi';
import type { ServiceSummary } from '@/types/api';

const iconMap = {
  Agents: <BrainCircuit size={16} />,
  Payments: <Wallet size={16} />,
  Infra: <Cpu size={16} />,
  Security: <ShieldCheck size={16} />,
  Assistants: <Bot size={16} />,
};

export function MarketplacePage() {
  const [services, setServices] = useState<ServiceSummary[]>([]);
  const [search, setSearch] = useState('');
  const [sort, setSort] = useState('recommended');
  const [activeCategory, setActiveCategory] = useState('All');

  useEffect(() => {
    let isMounted = true;

    const loadServices = async () => {
      try {
        const data = await agentApi.getServices();
        if (isMounted) {
          setServices(data);
        }
      } catch (error) {
        console.error('Failed to load services', error);
      }
    };

    const timer = window.setTimeout(loadServices, 600);
    return () => {
      isMounted = false;
      window.clearTimeout(timer);
    };
  }, []);

  const categories = ['All', ...Array.from(new Set(services.map((service) => service.category)))];

  const filteredServices = useMemo(() => {
    const normalized = services.filter((service) => {
      const matchesCategory = activeCategory === 'All' || service.category === activeCategory;
      const matchesSearch = [service.name, service.description, service.provider]
        .join(' ')
        .toLowerCase()
        .includes(search.toLowerCase());
      return matchesCategory && matchesSearch;
    });

    return normalized.sort((a, b) => {
      if (sort === 'rating') return b.rating - a.rating;
      if (sort === 'price') return a.price - b.price;
      return b.trustScore - a.trustScore;
    });
  }, [activeCategory, search, services, sort]);

  return (
    <PageContainer title="Marketplace">
      {/* Header Info Panel */}
      <Card className="border border-white/5 bg-gradient-to-br from-zinc-950/80 via-zinc-950/60 to-purple-950/20 glow-hover">
        <div className="flex flex-col gap-5 lg:flex-row lg:items-center lg:justify-between">
          <div className="max-w-2xl">
            <SectionTitle
              title="Discover verified capabilities"
              description="Deploy and route task execution queries directly to decentralized service pools."
            />
          </div>
          <div className="flex flex-wrap items-center gap-2 shrink-0">
            <Badge variant="info" className="border-indigo-500/25 bg-indigo-500/10 text-indigo-300">Catalog</Badge>
            <Badge variant="success">Verified On-Chain</Badge>
          </div>
        </div>
      </Card>

      {/* Filter and Search Bar controls */}
      <Card className="border border-white/5 bg-zinc-950/40 p-4">
        <div className="flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
          <CategoryFilter categories={categories} activeCategory={activeCategory} onChange={setActiveCategory} />
          <div className="flex flex-col gap-3 sm:flex-row sm:items-center">
            <div className="flex-1">
              <SearchInput
                placeholder="Search services"
                value={search}
                onChange={(event) => setSearch(event.target.value)}
                className="h-10 rounded-xl"
              />
            </div>
            <div className="shrink-0">
              <SortDropdown value={sort} onChange={setSort} />
            </div>
          </div>
        </div>
      </Card>

      {/* Main Services List */}
      {services.length === 0 ? (
        <SkeletonLoading />
      ) : (
        <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
          {filteredServices.map((service) => (
            <ServiceCard
              key={service.id}
              service={{
                id: service.id,
                name: service.name,
                description: service.description,
                provider: service.provider,
                price: `${service.price.toFixed(2)} ALGO`,
                latency: '120ms',
                rating: service.rating,
                category: service.category,
                verified: service.trustScore > 90,
                recommended: service.trustScore > 95,
                trending: service.rating >= 4.8,
                contractVerified: true,
                icon: iconMap[service.category as keyof typeof iconMap] ?? <Zap size={16} />,
              }}
            />
          ))}
        </div>
      )}

      {services.length > 0 && filteredServices.length === 0 ? (
        <Card className="border border-white/5 bg-zinc-950/40 text-center py-10">
          <p className="text-base font-semibold text-white">No matches found for your filter settings.</p>
          <p className="mt-1 text-xs text-slate-400">Try modifying query search words or selecting other categories.</p>
          <Button
            variant="secondary"
            className="mt-4 rounded-xl text-xs"
            onClick={() => {
              setSearch('');
              setActiveCategory('All');
            }}
          >
            Reset filter criteria
          </Button>
        </Card>
      ) : null}
    </PageContainer>
  );
}
