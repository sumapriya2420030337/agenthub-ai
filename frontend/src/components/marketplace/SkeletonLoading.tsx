export function SkeletonLoading() {
  return (
    <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
      {Array.from({ length: 6 }).map((_, index) => (
        <div key={index} className="h-72 animate-pulse rounded-[24px] border border-white/10 bg-slate-900/70 p-5">
          <div className="h-11 w-11 rounded-2xl bg-white/10" />
          <div className="mt-5 h-4 w-2/3 rounded bg-white/10" />
          <div className="mt-3 h-3 w-full rounded bg-white/10" />
          <div className="mt-2 h-3 w-4/5 rounded bg-white/10" />
          <div className="mt-6 h-24 rounded-2xl bg-white/10" />
        </div>
      ))}
    </div>
  );
}
