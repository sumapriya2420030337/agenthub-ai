import { cn } from '@/utils/cn';

interface InputProps extends React.InputHTMLAttributes<HTMLInputElement> {
  label?: string;
}

export function Input({ className, label, ...props }: InputProps) {
  const inputEl = (
    <input
      className={cn(
        'w-full rounded-2xl border border-white/10 bg-white/5 px-3.5 py-2.5 text-sm text-white outline-none ring-0 placeholder:text-slate-500 focus:border-sky-400/40 focus:bg-white/10 transition-all duration-200',
        className,
      )}
      {...props}
    />
  );

  if (!label) {
    return inputEl;
  }

  return (
    <label className="block space-y-2">
      <span className="text-sm font-medium text-slate-400">{label}</span>
      {inputEl}
    </label>
  );
}
