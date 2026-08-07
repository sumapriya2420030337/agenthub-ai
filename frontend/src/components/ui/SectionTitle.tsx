interface SectionTitleProps {
  title: string;
  description?: string;
}

export function SectionTitle({ title, description }: SectionTitleProps) {
  return (
    <div className="space-y-1">
      <h3 className="text-lg font-semibold text-white">{title}</h3>
      {description ? <p className="text-sm text-slate-400">{description}</p> : null}
    </div>
  );
}
