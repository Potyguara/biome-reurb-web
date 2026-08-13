import type { ReactNode } from "react";

type SummaryCardProps = {
  icon?: ReactNode;
  title: string;
  value: string | number;
  detail?: string | null;
};

export function SummaryCard({ icon, title, value, detail }: SummaryCardProps) {
  return (
    <div className="rounded-[1.5rem] border border-slate-200 bg-white p-5 shadow-sm">
      {icon ? <div className="text-green-700">{icon}</div> : null}

      <p className="mt-4 text-sm font-bold text-slate-500">{title}</p>

      <p className="mt-1 text-3xl font-black text-slate-950">{value}</p>

      {detail ? (
        <p className="mt-1 text-xs font-bold uppercase tracking-wider text-slate-400">
          {detail}
        </p>
      ) : null}
    </div>
  );
}
