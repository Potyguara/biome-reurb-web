import { normalizeLabel } from "@/lib/reurb/formatters";

type StatusTone = "green" | "amber" | "red" | "blue" | "purple" | "slate";

const classes: Record<StatusTone, string> = {
  green: "bg-green-100 text-green-800",
  amber: "bg-amber-100 text-amber-800",
  red: "bg-red-100 text-red-800",
  blue: "bg-blue-100 text-blue-800",
  purple: "bg-purple-100 text-purple-800",
  slate: "bg-slate-100 text-slate-700",
};

type StatusBadgeProps = {
  value: string | null | undefined;
  tone?: StatusTone;
  label?: string;
};

export function StatusBadge({
  value,
  tone = "slate",
  label,
}: StatusBadgeProps) {
  return (
    <span
      className={`inline-flex rounded-full px-3 py-1 text-xs font-black ${classes[tone]}`}
    >
      {label ?? normalizeLabel(value)}
    </span>
  );
}
