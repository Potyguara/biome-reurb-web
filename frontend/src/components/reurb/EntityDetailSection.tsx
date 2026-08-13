import type { ReactNode } from "react";

type EntityDetailSectionProps = {
  title: string;
  description?: string;
  icon?: ReactNode;
  actions?: ReactNode;
  children: ReactNode;
};

export function EntityDetailSection({
  title,
  description,
  icon,
  actions,
  children,
}: EntityDetailSectionProps) {
  return (
    <section className="rounded-[2rem] border border-slate-200 bg-white p-6 shadow-sm">
      <div className="flex flex-col gap-4 md:flex-row md:items-start md:justify-between">
        <div className="flex items-start gap-3">
          {icon ? (
            <div className="rounded-2xl bg-green-50 p-3 text-green-800">
              {icon}
            </div>
          ) : null}

          <div>
            <h2 className="text-xl font-black text-slate-950">{title}</h2>

            {description ? (
              <p className="mt-1 text-sm font-semibold leading-6 text-slate-500">
                {description}
              </p>
            ) : null}
          </div>
        </div>

        {actions}
      </div>

      <div className="mt-5">{children}</div>
    </section>
  );
}
