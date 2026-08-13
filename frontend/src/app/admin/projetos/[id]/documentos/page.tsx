"use client";

import { useEffect, useMemo, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import {
  AlertTriangle,
  ArrowLeft,
  BadgeCheck,
  FileText,
  FolderOpen,
  ImageIcon,
  Layers,
  Loader2,
  RefreshCw,
} from "lucide-react";

import {
  EmptyState,
  EntityListToolbar,
  EntityPageHeader,
  StatusBadge,
  SummaryCard,
} from "@/components/reurb";

import { api, clearToken, getStoredToken, setAuthToken } from "@/lib/api";
import { formatCpf, getApiErrorMessage } from "@/lib/reurb";

type Project = {
  id: string;
  name: string;
  municipality?: string | null;
  state?: string | null;
  neighborhood?: string | null;
};

type DocumentFolder = {
  seal_id: string;
  seal_code: string;

  lot_id: string | null;
  lot_code: string | null;

  responsible_name: string | null;
  responsible_cpf: string | null;

  documents_count: number;
  validated_count: number;
  pending_count: number;
  rejected_count: number;

  images_count: number;
  files_count: number;
};

type FolderFilter = "todos" | "pendente" | "validado" | "rejeitado";

export default function ProjectDocumentsPage() {
  const params = useParams<{ id: string }>();
  const router = useRouter();

  const projectId = params.id;

  const [project, setProject] = useState<Project | null>(null);
  const [folders, setFolders] = useState<DocumentFolder[]>([]);
  const [loading, setLoading] = useState(true);

  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState<FolderFilter>("todos");

  useEffect(() => {
    const timer = window.setTimeout(() => {
      void load();
    }, 0);

    return () => window.clearTimeout(timer);

    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [projectId]);

  async function load() {
    const token = getStoredToken();

    if (!token) {
      router.push("/login");
      return;
    }

    setAuthToken(token);
    setLoading(true);

    try {
      const [projectResponse, folderResponse] = await Promise.all([
        api.get<Project>(`/projects/${projectId}`),
        api.get<DocumentFolder[]>(`/projects/${projectId}/document-folders`),
      ]);

      setProject(projectResponse.data);
      setFolders(folderResponse.data ?? []);
    } catch (error) {
      const status = (error as { response?: { status?: number } }).response
        ?.status;

      if (status === 401 || status === 403) {
        clearToken();
        router.push("/login");
        return;
      }

      window.alert(
        getApiErrorMessage(
          error,
          "Não foi possível carregar as pastas documentais.",
        ),
      );
    } finally {
      setLoading(false);
    }
  }

  const filteredFolders = useMemo(() => {
    const term = search.trim().toLowerCase();

    return folders.filter((folder) => {
      const haystack = [
        folder.seal_code,
        folder.lot_code,
        folder.responsible_name,
        folder.responsible_cpf,
      ]
        .filter(Boolean)
        .join(" ")
        .toLowerCase();

      const matchesSearch = !term || haystack.includes(term);

      let matchesStatus = true;

      if (statusFilter === "pendente") {
        matchesStatus = folder.pending_count > 0;
      }

      if (statusFilter === "validado") {
        matchesStatus =
          folder.documents_count > 0 &&
          folder.validated_count === folder.documents_count;
      }

      if (statusFilter === "rejeitado") {
        matchesStatus = folder.rejected_count > 0;
      }

      return matchesSearch && matchesStatus;
    });
  }, [folders, search, statusFilter]);

  const totals = useMemo(() => {
    return folders.reduce(
      (acc, folder) => {
        acc.documents += folder.documents_count;
        acc.validated += folder.validated_count;
        acc.pending += folder.pending_count;
        acc.rejected += folder.rejected_count;
        acc.images += folder.images_count;
        return acc;
      },
      {
        documents: 0,
        validated: 0,
        pending: 0,
        rejected: 0,
        images: 0,
      },
    );
  }, [folders]);

  return (
    <main className="min-h-screen bg-slate-50 text-slate-950">
      <EntityPageHeader
        eyebrow="Conferência documental"
        title="Documentos por selagem"
        description="Os documentos do projeto estão organizados por selagem para permitir a análise cadastral de cada atendimento sem misturar arquivos de cidadãos e lotes diferentes."
        context={
          project
            ? `${project.name} · ${project.municipality ?? "-"}/${project.state ?? "-"} · ${project.neighborhood ?? "-"}`
            : null
        }
        backAction={
          <button
            type="button"
            onClick={() => router.push(`/admin/projetos/${projectId}`)}
            className="inline-flex w-fit items-center gap-2 rounded-2xl border border-slate-200 bg-white px-4 py-2 text-sm font-semibold text-slate-700 shadow-sm transition hover:bg-slate-50"
          >
            <ArrowLeft className="h-4 w-4" />
            Voltar ao projeto
          </button>
        }
        actions={
          <button
            type="button"
            onClick={() => void load()}
            disabled={loading}
            className="inline-flex items-center justify-center gap-2 rounded-2xl border border-slate-200 bg-white px-5 py-3 text-sm font-bold text-slate-700 shadow-sm transition hover:bg-slate-50 disabled:opacity-60"
          >
            {loading ? (
              <Loader2 className="h-4 w-4 animate-spin" />
            ) : (
              <RefreshCw className="h-4 w-4" />
            )}
            Atualizar
          </button>
        }
      />

      <section className="mx-auto max-w-7xl px-6 py-8">
        <div className="mb-8 grid gap-4 md:grid-cols-2 xl:grid-cols-5">
          <SummaryCard
            icon={<FolderOpen className="h-7 w-7" />}
            title="Selagens com documentos"
            value={folders.length}
          />

          <SummaryCard
            icon={<FileText className="h-7 w-7" />}
            title="Documentos"
            value={totals.documents}
          />

          <SummaryCard
            icon={<BadgeCheck className="h-7 w-7" />}
            title="Validados"
            value={totals.validated}
          />

          <SummaryCard
            icon={<AlertTriangle className="h-7 w-7" />}
            title="Pendentes"
            value={totals.pending}
          />

          <SummaryCard
            icon={<ImageIcon className="h-7 w-7" />}
            title="Imagens"
            value={totals.images}
          />
        </div>

        <div className="rounded-[2rem] border border-slate-200 bg-white p-6 shadow-sm">
          <div className="flex flex-col gap-5">
            <div>
              <h2 className="text-2xl font-black">Pastas documentais</h2>

              <p className="mt-1 text-sm font-semibold text-slate-500">
                {loading
                  ? "Carregando selagens..."
                  : `${filteredFolders.length} pasta(s) encontrada(s).`}
              </p>
            </div>

            <EntityListToolbar
              search={search}
              onSearchChange={setSearch}
              placeholder="Buscar por selo, lote, responsável ou CPF"
            >
              <select
                value={statusFilter}
                onChange={(event) =>
                  setStatusFilter(event.target.value as FolderFilter)
                }
                className="rounded-2xl border border-slate-200 bg-white px-4 py-3 text-sm font-bold text-slate-700 outline-none"
              >
                <option value="todos">Todos os status</option>
                <option value="pendente">Com pendências</option>
                <option value="validado">Totalmente validados</option>
                <option value="rejeitado">Com rejeitados</option>
              </select>
            </EntityListToolbar>
          </div>

          {loading ? (
            <div className="mt-6 rounded-3xl bg-slate-50 p-10 text-center">
              <Loader2 className="mx-auto h-10 w-10 animate-spin text-green-700" />
              <p className="mt-4 font-bold text-slate-600">
                Organizando documentos por selagem...
              </p>
            </div>
          ) : filteredFolders.length === 0 ? (
            <div className="mt-6">
              <EmptyState
                icon={<FolderOpen className="h-12 w-12" />}
                title="Nenhuma pasta documental encontrada"
                description="Não existem documentos vinculados às selagens para os filtros selecionados."
              />
            </div>
          ) : (
            <div className="mt-6 grid gap-4 lg:grid-cols-2">
              {filteredFolders.map((folder) => {
                const complete =
                  folder.documents_count > 0 &&
                  folder.validated_count === folder.documents_count;

                return (
                  <article
                    key={folder.seal_id}
                    className="rounded-[1.75rem] border border-slate-200 bg-slate-50 p-5 transition hover:border-green-300 hover:bg-green-50/30"
                  >
                    <div className="flex items-start gap-4">
                      <div className="flex h-14 w-14 shrink-0 items-center justify-center rounded-2xl bg-white text-green-700 shadow-sm">
                        <FolderOpen className="h-7 w-7" />
                      </div>

                      <div className="min-w-0 flex-1">
                        <div className="flex flex-wrap items-start justify-between gap-3">
                          <div>
                            <p className="text-xs font-black uppercase tracking-[0.2em] text-green-700">
                              Selagem
                            </p>

                            <h3 className="mt-1 text-xl font-black text-slate-950">
                              {folder.seal_code}
                            </h3>
                          </div>

                          <StatusBadge
                            value={complete ? "validado" : "pendente"}
                            tone={complete ? "green" : "amber"}
                            label={
                              complete
                                ? "Conferência completa"
                                : "Exige conferência"
                            }
                          />
                        </div>

                        <div className="mt-4 grid gap-2 text-sm font-semibold text-slate-600">
                          <p>
                            Responsável:{" "}
                            <span className="font-black text-slate-950">
                              {folder.responsible_name || "Não identificado"}
                            </span>
                          </p>

                          <p>
                            CPF:{" "}
                            <span className="text-slate-950">
                              {formatCpf(folder.responsible_cpf)}
                            </span>
                          </p>

                          <p>
                            Lote:{" "}
                            <span className="text-slate-950">
                              {folder.lot_code || "Sem lote vinculado"}
                            </span>
                          </p>
                        </div>

                        <div className="mt-5 grid grid-cols-2 gap-2 sm:grid-cols-4">
                          <MiniStat
                            label="Total"
                            value={folder.documents_count}
                          />
                          <MiniStat
                            label="Validados"
                            value={folder.validated_count}
                          />
                          <MiniStat
                            label="Pendentes"
                            value={folder.pending_count}
                          />
                          <MiniStat
                            label="Imagens"
                            value={folder.images_count}
                          />
                        </div>

                        <button
                          type="button"
                          onClick={() =>
                            router.push(
                              `/admin/projetos/${projectId}/documentos/${folder.seal_id}`,
                            )
                          }
                          className="mt-5 inline-flex w-full items-center justify-center gap-2 rounded-2xl bg-green-700 px-5 py-3 text-sm font-black text-white transition hover:bg-green-800"
                        >
                          <Layers className="h-4 w-4" />
                          Abrir pasta documental
                        </button>
                      </div>
                    </div>
                  </article>
                );
              })}
            </div>
          )}
        </div>
      </section>
    </main>
  );
}

function MiniStat({ label, value }: { label: string; value: number }) {
  return (
    <div className="rounded-xl bg-white px-3 py-2">
      <p className="text-[10px] font-black uppercase tracking-wider text-slate-400">
        {label}
      </p>
      <p className="mt-1 text-lg font-black text-slate-900">{value}</p>
    </div>
  );
}
