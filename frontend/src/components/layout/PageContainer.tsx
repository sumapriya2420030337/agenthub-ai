import { motion } from 'framer-motion';
import { cn } from '@/utils/cn';

interface PageContainerProps {
  children: React.ReactNode;
  className?: string;
  title?: string;
}

export function PageContainer({ children, className, title }: PageContainerProps) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.25 }}
      className={cn('space-y-6', className)}
    >
      {title ? (
        <div className="flex items-center justify-between">
          <h2 className="text-2xl font-semibold text-white">{title}</h2>
        </div>
      ) : null}
      {children}
    </motion.div>
  );
}
