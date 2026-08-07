import { cn } from '@/utils/cn';

interface CardProps extends React.HTMLAttributes<HTMLDivElement> {
  hover?: boolean;
}

export function Card({ children, className, hover = true, ...props }: CardProps) {
  return (
    <div
      className={cn(
        'glass-panel rounded-[24px] p-5 transition duration-200',
        hover ? 'hover:-translate-y-0.5 hover:scale-[1.01]' : '',
        className,
      )}
      {...props}
    >
      {children}
    </div>
  );
}
