from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

FILES = {
    "frontend/src/lib/reurb/formatters.ts": r'''
export function normalizeLabel(
  value: string | null | undefined,
): string {
  if (!value) return "-";

  return value
    .replaceAll("_", " ")
    .replace(/\b\w/g, (letter) => letter.toUpperCase());
}

export function formatNumber(
  value: number | null | undefined,
  maximumFractionDigits = 2,
): string {
  if (value === null || value === undefined) return "-";

  return new Intl.NumberFormat("pt-BR", {
    maximumFractionDigits,
  }).format(value);
}

export function formatMoney(
  value: number | null | undefined,
): string {
  if (value === null || value === undefined) return "-";

  return new Intl.NumberFormat("pt-BR", {
    style: "currency",
    currency: "BRL",
  }).format(value);
}

export function formatDateTime(
  value: string | null | undefined,
): string {
  if (!value) return "-";

  const date = new Date(value);

  if (Number.isNaN(date.getTime())) return "-";

  return new Intl.DateTimeFormat("pt-BR", {
    dateStyle: "short",
    timeStyle: "short",
  }).format(date);
}

export function formatDate(
  value: string | null | undefined,
): string {
  if (!value) return "-";

  const date = new Date(value);

  if (Number.isNaN(date.getTime())) return "-";

  return new Intl.DateTimeFormat("pt-BR", {
    dateStyle: "short",
  }).format(date);
}

export function formatPercent(
  value: number,
  maximumFractionDigits = 1,
): string {
  return new Intl.NumberFormat("pt-BR", {
    style: "percent",
    maximumFractionDigits,
  }).format(value);
}

export function formatCpf(
  value: string | null | undefined,
): string {
  if (!value) return "-";

  const digits = value.replace(/\D/g, "");

  if (digits.length !== 11) return value;

  return digits.replace(
    /(\d{3})(\d{3})(\d{3})(\d{2})/,
    "$1.$2.$3-$4",
  );
}

export function formatPhone(
  value: string | null | undefined,
): string {
  if (!value) return "-";

  const digits = value.replace(/\D/g, "");

  if (digits.length === 11) {
    return digits.replace(
      /(\d{2})(\d{5})(\d{4})/,
      "($1) $2-$3",
    );
  }

  if (digits.length === 10) {
    return digits.replace(
      /(\d{2})(\d{4})(\d{4})/,
      "($1) $2-$3",
    );
  }

  return value;
}

export function formatArea(
  value: number | null | undefined,
): string {
  if (value === null || value === undefined) return "-";

  return `${formatNumber(value)} m²`;
}

export function formatDistance(
  value: number | null | undefined,
): string {
  if (value === null || value === undefined) return "-";

  return `${formatNumber(value)} m`;
}
''',

    "frontend/src/lib/reurb/errors.ts": r'''
export function getApiErrorMessage(
  error: unknown,
  fallback: string,
): string {
  const responseData = (
    error as {
      response?: {
        data?: unknown;
        status?: number;
      };
    }
  ).response?.data;

  if (!responseData) return fallback;

  if (typeof responseData === "string") {
    return responseData;
  }

  if (
    typeof responseData === "object" &&
    responseData !== null
  ) {
    const data = responseData as Record<string, unknown>;

    if (typeof data.detail === "string") {
      return data.detail;
    }

    if (Array.isArray(data.detail)) {
      return data.detail
        .map((item) => {
          if (
            typeof item === "object" &&
            item !== null
          ) {
            const obj = item as Record<string, unknown>;

            const loc = Array.isArray(obj.loc)
              ? obj.loc.join(".")
              : "campo";

            const msg =
              typeof obj.msg === "string"
                ? obj.msg
                : "valor inválido";

            return `${loc}: ${msg}`;
          }

          return String(item);
        })
        .join("\n");
    }

    if (typeof data.message === "string") {
      return data.message;
    }

    if (typeof data.error === "string") {
      return data.error;
    }
  }

  return fallback;
}
''',

    "frontend/src/lib/reurb/entity-links.ts": r'''
export function projectBasePath(projectId: string) {
  return `/admin/projetos/${projectId}`;
}

export function projectLotPath(
  projectId: string,
  lotId: string,
) {
  return `${projectBasePath(projectId)}/lotes/${lotId}`;
}

export function projectSealPath(
  projectId: string,
  sealId: string,
) {
  return `${projectBasePath(projectId)}/selagens/${sealId}`;
}

export function projectSocialPath(
  projectId: string,
  socialId: string,
) {
  return `${projectBasePath(projectId)}/sociais/${socialId}`;
}

export function projectPhysicalPath(
  projectId: string,
  physicalId: string,
) {
  return `${projectBasePath(projectId)}/fisicos/${physicalId}`;
}

export function projectDocumentsPath(
  projectId: string,
  sealId?: string,
) {
  const base = `${projectBasePath(projectId)}/documentos`;

  return sealId ? `${base}/${sealId}` : base;
}
''',

    "frontend/src/components/reurb/SummaryCard.tsx": r'''
import type { ReactNode } from "react";

type SummaryCardProps = {
  icon?: ReactNode;
  title: string;
  value: string | number;
  detail?: string | null;
};

export function SummaryCard({
  icon,
  title,
  value,
  detail,
}: SummaryCardProps) {
  return (
    <div className="rounded-[1.5rem] border border-slate-200 bg-white p-5 shadow-sm">
      {icon ? (
        <div className="text-green-700">{icon}</div>
      ) : null}

      <p className="mt-4 text-sm font-bold text-slate-500">
        {title}
      </p>

      <p className="mt-1 text-3xl font-black text-slate-950">
        {value}
      </p>

      {detail ? (
        <p className="mt-1 text-xs font-bold uppercase tracking-wider text-slate-400">
          {detail}
        </p>
      ) : null}
    </div>
  );
}
''',

    "frontend/src/components/reurb/InfoCard.tsx": r'''
import type { ReactNode } from "react";

type InfoCardProps = {
  title: string;
  value: ReactNode;
  detail?: ReactNode;
};

export function InfoCard({
  title,
  value,
  detail,
}: InfoCardProps) {
  return (
    <div className="rounded-2xl border border-slate-100 bg-slate-50 p-4">
      <p className="text-xs font-black uppercase tracking-wider text-slate-400">
        {title}
      </p>

      <div className="mt-2 font-black text-slate-950">
        {value}
      </div>

      {detail ? (
        <div className="mt-1 text-xs font-semibold text-slate-500">
          {detail}
        </div>
      ) : null}
    </div>
  );
}
''',

    "frontend/src/components/reurb/StatusBadge.tsx": r'''
import { normalizeLabel } from "@/lib/reurb/formatters";

type StatusTone =
  | "green"
  | "amber"
  | "red"
  | "blue"
  | "purple"
  | "slate";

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
''',

    "frontend/src/components/reurb/EntityPageHeader.tsx": r'''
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
            <p className="text-xs font-black uppercase tracking-[0.4em] text-green-700">
              {eyebrow}
            </p>

            <h1 className="mt-3 text-4xl font-black tracking-tight text-slate-950">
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
            <div className="flex flex-wrap items-center gap-3">
              {actions}
            </div>
          ) : null}
        </div>
      </div>
    </section>
  );
}
''',

    "frontend/src/components/reurb/EntityListToolbar.tsx": r'''
import type { ReactNode } from "react";
import { Search } from "lucide-react";

type EntityListToolbarProps = {
  search: string;
  onSearchChange: (value: string) => void;
  placeholder?: string;
  children?: ReactNode;
};

export function EntityListToolbar({
  search,
  onSearchChange,
  placeholder = "Buscar...",
  children,
}: EntityListToolbarProps) {
  return (
    <div className="flex flex-col gap-3 lg:flex-row lg:items-center">
      <label className="relative min-w-0 flex-1">
        <Search className="pointer-events-none absolute left-4 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />

        <input
          type="search"
          value={search}
          onChange={(event) =>
            onSearchChange(event.target.value)
          }
          placeholder={placeholder}
          className="w-full rounded-2xl border border-slate-200 bg-white py-3 pl-11 pr-4 text-sm font-semibold text-slate-700 outline-none transition focus:border-green-600"
        />
      </label>

      {children}
    </div>
  );
}
''',

    "frontend/src/components/reurb/EntityDetailSection.tsx": r'''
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
            <h2 className="text-xl font-black text-slate-950">
              {title}
            </h2>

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
''',

    "frontend/src/components/reurb/EmptyState.tsx": r'''
import type { ReactNode } from "react";

type EmptyStateProps = {
  icon?: ReactNode;
  title: string;
  description?: string;
  action?: ReactNode;
};

export function EmptyState({
  icon,
  title,
  description,
  action,
}: EmptyStateProps) {
  return (
    <div className="rounded-3xl border border-dashed border-slate-300 bg-slate-50 p-10 text-center">
      {icon ? (
        <div className="mx-auto flex w-fit text-slate-400">
          {icon}
        </div>
      ) : null}

      <h3 className="mt-4 text-lg font-black text-slate-800">
        {title}
      </h3>

      {description ? (
        <p className="mx-auto mt-2 max-w-xl text-sm leading-6 text-slate-500">
          {description}
        </p>
      ) : null}

      {action ? (
        <div className="mt-5 flex justify-center">
          {action}
        </div>
      ) : null}
    </div>
  );
}
''',

    "frontend/src/components/reurb/index.ts": r'''
export { EmptyState } from "./EmptyState";
export { EntityDetailSection } from "./EntityDetailSection";
export { EntityListToolbar } from "./EntityListToolbar";
export { EntityPageHeader } from "./EntityPageHeader";
export { InfoCard } from "./InfoCard";
export { StatusBadge } from "./StatusBadge";
export { SummaryCard } from "./SummaryCard";
''',

    "frontend/src/lib/reurb/index.ts": r'''
export * from "./entity-links";
export * from "./errors";
export * from "./formatters";
''',
}

def main():
    print("======================================================")
    print("BIOME REURB - FRONTEND REFACTOR / FASE 1")
    print("======================================================")
    print()

    created = []
    updated = []

    for relative_path, content in FILES.items():
        path = ROOT / relative_path
        path.parent.mkdir(parents=True, exist_ok=True)

        normalized = content.lstrip("\n").rstrip() + "\n"

        if path.exists():
            current = path.read_text(encoding="utf-8")

            if current == normalized:
                print(f"[OK]      {relative_path}")
                continue

            backup = path.with_suffix(path.suffix + ".phase1.bak")

            if not backup.exists():
                backup.write_text(current, encoding="utf-8")

            path.write_text(normalized, encoding="utf-8")
            updated.append(relative_path)
            print(f"[UPDATE]  {relative_path}")
        else:
            path.write_text(normalized, encoding="utf-8")
            created.append(relative_path)
            print(f"[CREATE]  {relative_path}")

    print()
    print("======================================================")
    print("RESUMO")
    print("======================================================")
    print(f"Criados:     {len(created)}")
    print(f"Atualizados: {len(updated)}")
    print()
    print("Nenhuma page.tsx existente foi alterada nesta fase.")


if __name__ == "__main__":
    main()
