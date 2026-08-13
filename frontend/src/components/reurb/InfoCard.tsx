import type { ReactNode } from "react";

type InfoCardProps = {
  title: string;
  value: ReactNode;
  detail?: ReactNode;
};

export function InfoCard({ title, value, detail }: InfoCardProps) {
  return (
    <div className="rounded-2xl border border-slate-100 bg-slate-50 p-4">
      <p className="text-xs font-black uppercase tracking-wider text-slate-400">
        {title}
      </p>

      <div className="mt-2 font-black text-slate-950">{value}</div>

      {detail ? (
        <div className="mt-1 text-xs font-semibold text-slate-500">
          {detail}
        </div>
      ) : null}
    </div>
  );
}
