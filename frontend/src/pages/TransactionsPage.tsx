import { useEffect, useMemo, useState } from 'react';
import { motion } from 'framer-motion';
import { Copy, Search, ChevronLeft, ChevronRight } from 'lucide-react';
import { Badge } from '@/components/ui/Badge';
import { Button } from '@/components/ui/Button';
import { Card } from '@/components/ui/Card';
import { Input } from '@/components/ui/Input';
import { agentApi } from '@/services/agentApi';
import type { TransactionRecord } from '@/types/api';

const statusStyles: Record<string, 'success' | 'warning' | 'info'> = {
  Completed: 'success',
  Pending: 'warning',
  Failed: 'info',
};

export function TransactionsPage() {
  const [transactions, setTransactions] = useState<TransactionRecord[]>([]);
  const [query, setQuery] = useState('');
  const [statusFilter, setStatusFilter] = useState('All');
  const [page, setPage] = useState(1);

  useEffect(() => {
    const loadTransactions = async () => {
      try {
        const data = await agentApi.getTransactions();
        setTransactions(data);
      } catch (error) {
        console.error('Failed to load transactions', error);
      }
    };

    loadTransactions();
  }, []);
  const pageSize = 3;

  const filtered = useMemo(() => {
    return transactions.filter((tx) => {
      const matchesQuery = [tx.hash, tx.provider, tx.buyer, tx.status].join(' ').toLowerCase().includes(query.toLowerCase());
      const matchesStatus = statusFilter === 'All' || tx.status === statusFilter;
      return matchesQuery && matchesStatus;
    });
  }, [query, statusFilter]);

  const totalPages = Math.max(1, Math.ceil(filtered.length / pageSize));
  const visible = filtered.slice((page - 1) * pageSize, page * pageSize);

  return (
    <div className="space-y-6 pb-8">
      <motion.section
        initial={{ opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.25 }}
        className="overflow-hidden rounded-[32px] border border-sky-400/20 bg-gradient-to-br from-slate-900 via-slate-900 to-slate-800 p-6 shadow-soft sm:p-8"
      >
        <div className="flex flex-col gap-6 lg:flex-row lg:items-end lg:justify-between">
          <div className="max-w-2xl space-y-3">
            <Badge variant="info" className="w-fit">
              Transaction Ledger
            </Badge>
            <h1 className="text-3xl font-semibold tracking-tight text-white sm:text-4xl">
              Professional settlement history for the commerce network.
            </h1>
            <p className="text-sm leading-7 text-slate-300 sm:text-base">
              Track provider payouts, buyer payments, and performance latency in one responsive history view.
            </p>
          </div>

          <div className="flex flex-wrap gap-3">
            <Button variant="secondary">Filter</Button>
            <Button variant="primary">Export</Button>
          </div>
        </div>
      </motion.section>

      <Card className="overflow-hidden border border-white/10 bg-slate-950/50">
        <div className="flex flex-col gap-4 border-b border-white/10 p-4 md:flex-row md:items-center md:justify-between">
          <div className="flex-1">
            <div className="relative">
              <Search size={16} className="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-slate-500" />
              <Input
                className="pl-9"
                placeholder="Search hash, provider, buyer..."
                value={query}
                onChange={(event) => {
                  setQuery(event.target.value);
                  setPage(1);
                }}
              />
            </div>
          </div>
          <div className="flex flex-wrap gap-3">
            <select
              className="rounded-2xl border border-white/10 bg-white/10 px-3.5 py-2.5 text-sm text-white outline-none"
              value={statusFilter}
              onChange={(event) => {
                setStatusFilter(event.target.value);
                setPage(1);
              }}
            >
              <option value="All" className="text-slate-900">All</option>
              <option value="Completed" className="text-slate-900">Completed</option>
              <option value="Pending" className="text-slate-900">Pending</option>
              <option value="Failed" className="text-slate-900">Failed</option>
            </select>
          </div>
        </div>

        <div className="overflow-x-auto">
          <table className="min-w-full text-left text-sm text-slate-300">
            <thead className="bg-slate-900/70 text-xs uppercase tracking-[0.2em] text-slate-400">
              <tr>
                <th className="px-4 py-3">Hash</th>
                <th className="px-4 py-3">Provider</th>
                <th className="px-4 py-3">Buyer</th>
                <th className="px-4 py-3">Price</th>
                <th className="px-4 py-3">Status</th>
                <th className="px-4 py-3">Date</th>
                <th className="px-4 py-3">Latency</th>
              </tr>
            </thead>
            <tbody>
              {visible.map((tx) => (
                <tr key={tx.hash} className="border-t border-white/10 bg-slate-950/40">
                  <td className="px-4 py-4">
                    <div className="flex items-center gap-2">
                      <span className="font-mono text-white">{tx.hash}</span>
                      <button className="rounded-lg border border-white/10 bg-white/5 p-1.5 text-sky-300 transition hover:bg-white/10">
                        <Copy size={14} />
                      </button>
                    </div>
                  </td>
                  <td className="px-4 py-4 text-white">{tx.provider}</td>
                  <td className="px-4 py-4">{tx.buyer}</td>
                  <td className="px-4 py-4 text-white">${tx.price.toLocaleString()}</td>
                  <td className="px-4 py-4">
                    <Badge variant={statusStyles[tx.status] ?? 'default'}>{tx.status}</Badge>
                  </td>
                  <td className="px-4 py-4">{tx.date}</td>
                  <td className="px-4 py-4">{tx.latency}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <div className="flex flex-col gap-3 border-t border-white/10 p-4 md:flex-row md:items-center md:justify-between">
          <p className="text-sm text-slate-400">
            Showing {Math.min(pageSize, visible.length)} of {filtered.length} results
          </p>
          <div className="flex items-center gap-2">
            <Button variant="secondary" size="sm" onClick={() => setPage((value) => Math.max(1, value - 1))} disabled={page === 1}>
              <ChevronLeft size={16} />
              Prev
            </Button>
            <span className="rounded-2xl border border-white/10 bg-white/5 px-3 py-2 text-sm text-slate-300">
              {page} / {totalPages}
            </span>
            <Button variant="secondary" size="sm" onClick={() => setPage((value) => Math.min(totalPages, value + 1))} disabled={page === totalPages}>
              Next
              <ChevronRight size={16} />
            </Button>
          </div>
        </div>
      </Card>
    </div>
  );
}
