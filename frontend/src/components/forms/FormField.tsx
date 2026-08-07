import { cn } from '@/utils/cn';

interface FormFieldProps extends React.LabelHTMLAttributes<HTMLLabelElement> {
  label: string;
  hint?: string;
  children: React.ReactNode;
}

export function FormField({ label, hint, children, className, ...props }: FormFieldProps) {
  return (
    <label className={cn('block space-y-2', className)} {...props}>
      <div className="flex items-center justify-between">
        <span className="text-sm font-medium text-slate-200">{label}</span>
        {hint ? <span className="text-xs text-slate-500">{hint}</span> : null}
      </div>
      {children}
    </label>
  );
}
