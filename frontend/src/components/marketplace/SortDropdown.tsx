interface SortDropdownProps {
  value: string;
  onChange: (value: string) => void;
}

export function SortDropdown({ value, onChange }: SortDropdownProps) {
  return (
    <select
      value={value}
      onChange={(event) => onChange(event.target.value)}
      className="rounded-2xl border border-white/10 bg-white/10 px-3 py-2.5 text-sm text-white outline-none"
    >
      <option value="recommended">Recommended</option>
      <option value="rating">Highest rated</option>
      <option value="latency">Lowest latency</option>
      <option value="price">Lowest price</option>
    </select>
  );
}
