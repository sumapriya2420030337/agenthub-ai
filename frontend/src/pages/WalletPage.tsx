import { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import { Copy, Wallet as WalletIcon, ArrowUpRight, ShieldCheck, CircleDollarSign } from 'lucide-react';
import { Badge } from '@/components/ui/Badge';
import { Button } from '@/components/ui/Button';
import { Card } from '@/components/ui/Card';
import { agentApi } from '@/services/agentApi';
import type { TransactionRecord, WalletSummary } from '@/types/api';
import { toast } from 'sonner';

export function WalletPage() {
  const [wallet, setWallet] = useState<WalletSummary | null>(null);
  const [transactions, setTransactions] = useState<TransactionRecord[]>([]);

  useEffect(() => {
    const loadWallet = async () => {
      try {
        const [walletData, transactionData] = await Promise.all([agentApi.getWallet(), agentApi.getTransactions()]);
        setWallet(walletData);
        setTransactions(transactionData);
      } catch (error) {
        console.error('Failed to load wallet data', error);
      }
    };

    loadWallet();
  }, []);

  const copyToClipboard = (text: string) => {
    navigator.clipboard.writeText(text);
    toast.success('Address copied to clipboard');
  };

  if (!wallet) {
    return null;
  }

  return (
    <div className="space-y-6 pb-8">
      {/* Hero Header */}
      <motion.section
        initial={{ opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.25 }}
        className="overflow-hidden rounded-[32px] border border-white/5 bg-gradient-to-br from-zinc-950 via-zinc-950 to-zinc-900 p-6 shadow-2xl sm:p-8"
      >
        <div className="flex flex-col gap-6 lg:flex-row lg:items-center lg:justify-between border-b border-white/5 pb-6">
          <div className="max-w-2xl space-y-2.5">
            <Badge variant="info" className="w-fit border-indigo-500/25 bg-indigo-500/10 text-indigo-300">
              <WalletIcon size={13} className="mr-1.5" />
              Wallet Center
            </Badge>
            <h1 className="text-3xl font-bold tracking-tight text-white">
              Secure capability wallet.
            </h1>
            <p className="text-sm text-slate-400 leading-relaxed">
              Verify address configurations, sign capability tokens, monitor settlement balances, and audit payment streams.
            </p>
          </div>

          <div className="flex flex-wrap gap-2.5 shrink-0">
            <Button variant="primary" className="h-9 px-4 rounded-xl text-xs font-semibold">Connect</Button>
            <Button variant="secondary" className="h-9 px-4 rounded-xl text-xs font-semibold">Disconnect</Button>
          </div>
        </div>

        {/* Address and Stats */}
        <div className="mt-6 grid gap-4 xl:grid-cols-[1.25fr_0.75fr]">
          <Card className="border border-white/5 bg-zinc-900/10 p-5 flex flex-col justify-between">
            <div className="flex items-center justify-between border-b border-white/5 pb-4">
              <div className="space-y-0.5 min-w-0">
                <p className="text-[10px] font-bold uppercase tracking-wider text-slate-500">Wallet Account ID</p>
                <p className="font-mono text-xs text-indigo-300 truncate">{wallet.address}</p>
              </div>
              <button
                onClick={() => copyToClipboard(wallet.address)}
                className="rounded-lg border border-white/5 bg-zinc-900 p-2 text-indigo-400 hover:text-white transition"
              >
                <Copy size={14} />
              </button>
            </div>

            <div className="mt-5 grid gap-4 sm:grid-cols-3">
              <div className="rounded-xl border border-white/5 bg-zinc-950 p-4">
                <p className="text-[10px] font-semibold text-slate-500 uppercase tracking-wider">Account Balance</p>
                <p className="mt-1 text-lg font-bold text-white tracking-tight">{wallet.balance.toLocaleString()} ALGO</p>
              </div>
              <div className="rounded-xl border border-white/5 bg-zinc-950 p-4">
                <p className="text-[10px] font-semibold text-slate-500 uppercase tracking-wider">Active network</p>
                <p className="mt-1 text-xs font-semibold text-slate-300">{wallet.network}</p>
              </div>
              <div className="rounded-xl border border-white/5 bg-zinc-950 p-4">
                <p className="text-[10px] font-semibold text-slate-500 uppercase tracking-wider">Custody State</p>
                <div className="mt-1 flex items-center gap-1.5 text-emerald-400 text-xs font-bold">
                  <ShieldCheck size={14} />
                  <span>{wallet.status}</span>
                </div>
              </div>
            </div>
          </Card>

          <Card className="border border-white/5 bg-zinc-900/10 p-5 flex flex-col justify-between">
            <div className="flex items-center gap-2 text-indigo-400 border-b border-white/5 pb-3">
              <CircleDollarSign size={15} />
              <p className="text-xs font-bold uppercase tracking-wider">Payment Streams</p>
            </div>
            <div className="mt-4 grid gap-3 grid-cols-2">
              <div className="rounded-xl border border-white/5 bg-zinc-950 p-3.5">
                <div className="flex items-center justify-between">
                  <p className="text-[10px] font-semibold text-slate-500 uppercase tracking-wider">Pending</p>
                  <Badge variant="warning" className="border-amber-500/25 bg-amber-500/10 text-amber-300">3 active</Badge>
                </div>
                <p className="mt-1.5 text-base font-bold text-white tracking-tight">${wallet.pendingPayments.toLocaleString()}</p>
              </div>
              <div className="rounded-xl border border-white/5 bg-zinc-950 p-3.5">
                <div className="flex items-center justify-between">
                  <p className="text-[10px] font-semibold text-slate-500 uppercase tracking-wider">Settled</p>
                  <Badge variant="success" className="border-emerald-500/25 bg-emerald-500/10 text-emerald-300">18 total</Badge>
                </div>
                <p className="mt-1.5 text-base font-bold text-white tracking-tight">${wallet.completedPayments.toLocaleString()}</p>
              </div>
            </div>
          </Card>
        </div>
      </motion.section>

      {/* Vault Cards and activity lists */}
      <section className="grid gap-6 lg:grid-cols-[0.9fr_1.1fr]">
        <Card className="border border-white/5 bg-zinc-950/40 glow-hover">
          <div className="flex items-center justify-between border-b border-white/5 pb-4">
            <div>
              <p className="text-xs font-bold uppercase tracking-[0.2em] text-slate-500">Vault accounts</p>
              <h2 className="mt-1 text-base font-bold text-white tracking-tight">System sub-wallets</h2>
            </div>
            <Badge variant="info" className="border-indigo-500/25 bg-indigo-500/10 text-indigo-300">Audited</Badge>
          </div>

          <div className="mt-5 space-y-3">
            {[
              { label: 'Primary Operating Escrow', value: '7,200 ALGO' },
              { label: 'HTTP 402 Paywall Reserves', value: '1,220 ALGO' },
            ].map((item) => (
              <div
                key={item.label}
                className="rounded-xl border border-white/5 bg-gradient-to-br from-indigo-500/5 via-zinc-950/70 to-purple-500/5 p-4 hover:border-white/10 transition"
              >
                <div className="flex items-center justify-between">
                  <div className="space-y-1">
                    <p className="text-xs text-slate-400 font-semibold">{item.label}</p>
                    <p className="text-lg font-bold text-white tracking-tight">{item.value}</p>
                  </div>
                  <div className="rounded-xl border border-white/5 bg-zinc-950 p-2 text-indigo-400">
                    <WalletIcon size={14} />
                  </div>
                </div>
              </div>
            ))}
          </div>
        </Card>

        <Card className="border border-white/5 bg-zinc-950/40 glow-hover">
          <div className="flex items-center justify-between border-b border-white/5 pb-4">
            <div>
              <p className="text-xs font-bold uppercase tracking-[0.2em] text-slate-500">On-Chain logs</p>
              <h2 className="mt-1 text-base font-bold text-white tracking-tight">Recent ledger payouts</h2>
            </div>
            <Badge variant="success" className="border-emerald-500/25 bg-emerald-500/10 text-emerald-300">Live feed</Badge>
          </div>

          <div className="mt-5 space-y-3">
            {transactions.map((tx) => (
              <div
                key={tx.id}
                className="flex flex-col gap-3 rounded-xl border border-white/5 bg-zinc-950/50 p-4 sm:flex-row sm:items-center sm:justify-between hover:border-white/10 transition"
              >
                <div className="flex items-center gap-3">
                  <div className="rounded-lg border border-white/5 bg-zinc-900 p-2 text-indigo-400">
                    <ArrowUpRight size={14} />
                  </div>
                  <div className="space-y-0.5">
                    <p className="text-sm font-semibold text-white tracking-tight">{tx.provider}</p>
                    <p className="text-xs text-slate-500 font-medium">
                      Hash: <span className="font-mono text-indigo-300">{tx.hash}</span> • {tx.date}
                    </p>
                  </div>
                </div>
                <div className="flex items-center gap-3 self-end sm:self-auto">
                  <p className="text-sm font-bold text-white tracking-tight">${tx.price.toLocaleString()}</p>
                  <Badge
                    variant={
                      tx.status === 'Completed' ? 'success' : tx.status === 'Pending' ? 'warning' : 'info'
                    }
                  >
                    {tx.status}
                  </Badge>
                </div>
              </div>
            ))}
          </div>
        </Card>
      </section>
    </div>
  );
}
