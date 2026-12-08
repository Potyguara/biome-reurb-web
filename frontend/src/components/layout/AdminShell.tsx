"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useEffect, useMemo, useState } from "react";
import {
  ChevronRight,
  ClipboardCheck,
  Download,
  FileText,
  FolderKanban,
  History,
  Home,
  LayoutDashboard,
  LogOut,
  Map,
  Menu,
  Plus,
  SquareStack,
  Upload,
  Users,
  UsersRound,
  X,
} from "lucide-react";

import { api, clearToken, getStoredToken } from "@/lib/api";

type CurrentUser = {
  id: string;
  name: string;
  email: string;
  is_global_admin: boolean;
  role_label?: string;
};

type ProjectItem = {
  id: string;
  name: string;
  municipality: string;
  state: string;
};

const PROJECT_SECTIONS = [
  { slug: "", label: "Visão geral", icon: LayoutDashboard },
  { slug: "mapa", label: "Mapa do núcleo", icon: Map },
  { slug: "lotes", label: "Lotes", icon: SquareStack },
  { slug: "selagens", label: "Selagens", icon: ClipboardCheck },
  { slug: "sociais", label: "Cadastro social", icon: UsersRound },
  { slug: "fisicos", label: "Cadastro físico", icon: Home },
  { slug: "documentos", label: "Documentos", icon: FileText },
  { slug: "importacoes", label: "Importações", icon: Upload },
  { slug: "exportacoes", label: "Exportações", icon: Download },
  { slug: "auditoria", label: "Auditoria", icon: History },
];

function initials(name: string | undefined) {
  if (!name) return "··";
  const parts = name.trim().split(/\s+/);
  return ((parts[0]?.[0] ?? "") + (parts.length > 1 ? parts[parts.length - 1][0] : "")).toUpperCase();
}

export default function AdminShell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname() ?? "/admin";
  const router = useRouter();
  const [user, setUser] = useState<CurrentUser | null>(null);
  const [projects, setProjects] = useState<ProjectItem[]>([]);
  const [open, setOpen] = useState(false);

  const projectMatch = pathname.match(/^\/admin\/projetos\/([0-9a-f-]{36})(?:\/([^/]+))?/i);
  const projectId = projectMatch?.[1] ?? null;
  const section = projectMatch?.[2] ?? "";

  useEffect(() => {
    if (!getStoredToken()) return;
    api
      .get<CurrentUser>("/auth/me")
      .then((r) => setUser(r.data))
      .catch(() => undefined);
    api
      .get<ProjectItem[]>("/projects")
      .then((r) => setProjects(r.data))
      .catch(() => undefined);
  }, []);

  useEffect(() => setOpen(false), [pathname]);

  const currentProject = useMemo(
    () => projects.find((p) => p.id === projectId) ?? null,
    [projects, projectId],
  );

  const crumbs = useMemo(() => {
    const list: { label: string; href?: string }[] = [{ label: "Painel", href: "/admin" }];
    if (pathname.startsWith("/admin/usuarios")) list.push({ label: "Usuários" });
    if (pathname.startsWith("/admin/projetos/novo")) list.push({ label: "Novo projeto" });
    if (projectId) {
      list.push({
        label: currentProject?.name ?? "Projeto",
        href: `/admin/projetos/${projectId}`,
      });
      const s = PROJECT_SECTIONS.find((item) => item.slug === section);
      if (s && s.slug) list.push({ label: s.label, href: `/admin/projetos/${projectId}/${s.slug}` });
      if (pathname.split("/").length > 6) list.push({ label: "Detalhe" });
    }
    return list;
  }, [pathname, projectId, section, currentProject]);

  function logout() {
    clearToken();
    router.push("/login");
  }

  const navLink = (href: string, active: boolean) =>
    `group flex items-center gap-3 rounded-lg px-3 py-2 text-[13.5px] font-medium transition ${
      active
        ? "bg-white/[0.09] text-white shadow-[inset_3px_0_0_0_var(--amazonika-green-bright)]"
        : "text-white/65 hover:bg-white/[0.05] hover:text-white"
    }`;

  const sidebar = (
    <div className="flex h-full flex-col">
      <Link href="/admin" className="flex items-center gap-3 px-5 pb-6 pt-6">
        {/* eslint-disable-next-line @next/next/no-img-element */}
        <img src="/brand/amazonika-simbolo.png" alt="" className="h-9 w-auto" />
        <span className="leading-tight">
          <span className="block text-[11px] font-semibold uppercase tracking-[0.32em] text-white/55">
            Amazonika
          </span>
          <span className="block text-[17px] font-bold tracking-tight text-white">REURB</span>
        </span>
      </Link>

      <nav className="flex-1 space-y-6 overflow-y-auto px-3 pb-6">
        <div className="space-y-0.5">
          <p className="px-3 pb-2 text-[10.5px] font-semibold uppercase tracking-[0.18em] text-white/35">
            Geral
          </p>
          <Link href="/admin" className={navLink("/admin", pathname === "/admin")}>
            <LayoutDashboard className="h-[18px] w-[18px]" />
            Painel
          </Link>
          {user?.is_global_admin !== false && (
            <Link href="/admin/usuarios" className={navLink("/admin/usuarios", pathname.startsWith("/admin/usuarios"))}>
              <Users className="h-[18px] w-[18px]" />
              Usuários
            </Link>
          )}
        </div>

        <div className="space-y-0.5">
          <div className="flex items-center justify-between px-3 pb-2">
            <p className="text-[10.5px] font-semibold uppercase tracking-[0.18em] text-white/35">
              Projetos
            </p>
            {user?.is_global_admin && (
              <Link
                href="/admin/projetos/novo"
                title="Novo projeto"
                className="rounded-md p-1 text-white/50 transition hover:bg-white/10 hover:text-white"
              >
                <Plus className="h-4 w-4" />
              </Link>
            )}
          </div>

          {projects.length === 0 && (
            <p className="px-3 text-xs text-white/40">Nenhum projeto vinculado.</p>
          )}

          {projects.map((project) => {
            const isCurrent = project.id === projectId;
            return (
              <div key={project.id}>
                <Link
                  href={`/admin/projetos/${project.id}`}
                  className={`flex items-start gap-3 rounded-lg px-3 py-2 text-[13.5px] transition ${
                    isCurrent ? "text-white" : "text-white/65 hover:bg-white/[0.05] hover:text-white"
                  }`}
                >
                  <FolderKanban className="mt-0.5 h-[18px] w-[18px] shrink-0" />
                  <span className="min-w-0">
                    <span className="block truncate font-semibold">{project.name}</span>
                    <span className="block truncate text-[11.5px] text-white/40">
                      {project.municipality}/{project.state}
                    </span>
                  </span>
                </Link>

                {isCurrent && (
                  <div className="ml-[21px] mt-1 space-y-0.5 border-l border-white/10 pl-2.5">
                    {PROJECT_SECTIONS.map((item) => {
                      const href = `/admin/projetos/${project.id}${item.slug ? `/${item.slug}` : ""}`;
                      const Icon = item.icon;
                      return (
                        <Link key={item.slug} href={href} className={navLink(href, section === item.slug)}>
                          <Icon className="h-4 w-4" />
                          {item.label}
                        </Link>
                      );
                    })}
                  </div>
                )}
              </div>
            );
          })}
        </div>
      </nav>

      <div className="border-t border-white/10 p-3">
        <div className="flex items-center gap-3 rounded-lg px-2 py-2">
          <span className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-[var(--amazonika-green)] text-xs font-bold text-white">
            {initials(user?.name)}
          </span>
          <span className="min-w-0 flex-1">
            <span className="block truncate text-[13px] font-semibold text-white">{user?.name ?? "…"}</span>
            <span className="block truncate text-[11.5px] text-white/45">{user?.role_label ?? user?.email ?? ""}</span>
          </span>
          <button
            type="button"
            onClick={logout}
            title="Sair"
            className="rounded-md p-2 text-white/50 transition hover:bg-white/10 hover:text-white"
          >
            <LogOut className="h-4 w-4" />
          </button>
        </div>
      </div>
    </div>
  );

  return (
    <div className="min-h-screen bg-[var(--surface)]">
      <aside className="fixed inset-y-0 left-0 z-40 hidden w-[264px] bg-[var(--amazonika-graphite)] lg:block">
        {sidebar}
      </aside>

      {open && (
        <div className="fixed inset-0 z-50 lg:hidden">
          <div className="absolute inset-0 bg-black/50" onClick={() => setOpen(false)} />
          <aside className="absolute inset-y-0 left-0 w-[280px] bg-[var(--amazonika-graphite)]">
            <button
              type="button"
              onClick={() => setOpen(false)}
              className="absolute right-3 top-5 rounded-md p-2 text-white/60 hover:bg-white/10"
            >
              <X className="h-5 w-5" />
            </button>
            {sidebar}
          </aside>
        </div>
      )}

      <div className="lg:pl-[264px]">
        <header className="sticky top-0 z-30 flex h-14 items-center gap-3 border-b border-slate-200/80 bg-white/90 px-4 backdrop-blur lg:px-8">
          <button
            type="button"
            onClick={() => setOpen(true)}
            className="rounded-md p-2 text-slate-600 hover:bg-slate-100 lg:hidden"
          >
            <Menu className="h-5 w-5" />
          </button>
          <nav className="flex min-w-0 items-center gap-1.5 text-[13px]">
            {crumbs.map((crumb, index) => {
              const last = index === crumbs.length - 1;
              return (
                <span key={`${crumb.label}-${index}`} className="flex min-w-0 items-center gap-1.5">
                  {index > 0 && <ChevronRight className="h-3.5 w-3.5 shrink-0 text-slate-300" />}
                  {crumb.href && !last ? (
                    <Link href={crumb.href} className="truncate text-slate-500 hover:text-slate-900">
                      {crumb.label}
                    </Link>
                  ) : (
                    <span className="truncate font-semibold text-slate-900">{crumb.label}</span>
                  )}
                </span>
              );
            })}
          </nav>
          <span className="ml-auto hidden items-center gap-2 text-[12px] font-medium text-slate-500 sm:flex">
            <span className="h-2 w-2 rounded-full bg-[var(--amazonika-green-bright)]" />
            Amazonika Engenharia
          </span>
        </header>

        <div className="admin-content">{children}</div>
      </div>
    </div>
  );
}
