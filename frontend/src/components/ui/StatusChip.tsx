import { cn } from '@/utils/cn';

interface StatusChipProps extends React.HTMLAttributes<HTMLSpanElement> {
  status: 'online' | 'syncing' | 'paused';
}

export function StatusChip({ status, className, ...props }: StatusChipProps) {
  const styles = {
    online: 'bg-emerald-500/10 text-emerald-300',
    syncing: 'bg-sky-500/10 text-sky-300',
    paused: 'bg-amber-500/10 text-amber-300',
  };

  return (
    <span className={cn('inline-flex items-center rounded-full px-2.5 py-1 text-xs font-medium', styles[status], className)} {...props}>
      {status}
    </span>
  );
}
