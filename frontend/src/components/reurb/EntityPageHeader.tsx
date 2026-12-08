import type { ReactNode } from "react";

type EntityPageHeaderProps = {
  eyebrow: string;
  title: string;
  description?: string;
  context?: string | null;
  backAction?: ReactNode;
  actions?: ReactNode;
};

export function EntityPageHeader({
  eyebrow,
  title,
  description,
  context,
  backAction,
  actions,
}: EntityPageHeaderProps) {
  return (
    <section className="border-b border-slate-200 bg-white">
      <div className="mx-auto flex max-w-7xl flex-col gap-6 px-6 py-7">
        {backAction}

        <div className="flex flex-col gap-5 md:flex-row md:items-end md:justify-between">
          <div>
            <p className="text-xs font-black uppercase tracking-[0.18em] text-green-700">
              {eyebrow}
            </p>

            <h1 className="mt-3 text-2xl font-extrabold tracking-tight text-slate-950">
              {title}
            </h1>

            {description ? (
              <p className="mt-2 max-w-3xl text-sm leading-6 text-slate-600">
                {description}
              </p>
            ) : null}

            {context ? (
              <p className="mt-2 text-xs font-bold uppercase tracking-wider text-slate-400">
                {context}
              </p>
            ) : null}
          </div>

          {actions ? (
            <div className="flex flex-wrap items-center gap-3">{actions}</div>
          ) : null}
        </div>
      </div>
    </section>
  );
}
