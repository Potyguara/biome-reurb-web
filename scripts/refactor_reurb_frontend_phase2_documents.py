from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

LIST_PAGE = ROOT / "frontend/src/app/admin/projetos/[id]/documentos/page.tsx"
DETAIL_PAGE = ROOT / "frontend/src/app/admin/projetos/[id]/documentos/[sealId]/page.tsx"


def backup(path: Path) -> None:
    if not path.exists():
        return

    backup_path = path.with_suffix(path.suffix + ".phase2.bak")

    if not backup_path.exists():
        backup_path.write_text(
            path.read_text(encoding="utf-8"),
            encoding="utf-8",
        )


LIST_CONTENT = r'''"use client";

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
import {
  formatCpf,
  getApiErrorMessage,
} from "@/lib/reurb";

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

type FolderFilter =
  | "todos"
  | "pendente"
  | "validado"
  | "rejeitado";

export default function ProjectDocumentsPage() {
  const params = useParams<{ id: string }>();
  const router = useRouter();

  const projectId = params.id;

  const [project, setProject] = useState<Project | null>(null);
  const [folders, setFolders] = useState<DocumentFolder[]>([]);
  const [loading, setLoading] = useState(true);

  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] =
    useState<FolderFilter>("todos");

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
      const [projectResponse, folderResponse] =
        await Promise.all([
          api.get<Project>(`/projects/${projectId}`),
          api.get<DocumentFolder[]>(
            `/projects/${projectId}/document-folders`,
          ),
        ]);

      setProject(projectResponse.data);
      setFolders(folderResponse.data ?? []);
    } catch (error) {
      const status = (
        error as { response?: { status?: number } }
      ).response?.status;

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

      const matchesSearch =
        !term || haystack.includes(term);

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
            onClick={() =>
              router.push(`/admin/projetos/${projectId}`)
            }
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
              <h2 className="text-2xl font-black">
                Pastas documentais
              </h2>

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
                  setStatusFilter(
                    event.target.value as FolderFilter,
                  )
                }
                className="rounded-2xl border border-slate-200 bg-white px-4 py-3 text-sm font-bold text-slate-700 outline-none"
              >
                <option value="todos">
                  Todos os status
                </option>
                <option value="pendente">
                  Com pendências
                </option>
                <option value="validado">
                  Totalmente validados
                </option>
                <option value="rejeitado">
                  Com rejeitados
                </option>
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
                  folder.validated_count ===
                    folder.documents_count;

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
                            value={
                              complete
                                ? "validado"
                                : "pendente"
                            }
                            tone={
                              complete ? "green" : "amber"
                            }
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
                              {folder.responsible_name ||
                                "Não identificado"}
                            </span>
                          </p>

                          <p>
                            CPF:{" "}
                            <span className="text-slate-950">
                              {formatCpf(
                                folder.responsible_cpf,
                              )}
                            </span>
                          </p>

                          <p>
                            Lote:{" "}
                            <span className="text-slate-950">
                              {folder.lot_code ||
                                "Sem lote vinculado"}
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

function MiniStat({
  label,
  value,
}: {
  label: string;
  value: number;
}) {
  return (
    <div className="rounded-xl bg-white px-3 py-2">
      <p className="text-[10px] font-black uppercase tracking-wider text-slate-400">
        {label}
      </p>
      <p className="mt-1 text-lg font-black text-slate-900">
        {value}
      </p>
    </div>
  );
}
'''


DETAIL_CONTENT = r'''"use client";

import { useEffect, useMemo, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import {
  AlertTriangle,
  ArrowLeft,
  BadgeCheck,
  Download,
  FileText,
  ImageIcon,
  Loader2,
  RefreshCw,
  Trash2,
  User,
} from "lucide-react";

import {
  EmptyState,
  EntityDetailSection,
  EntityPageHeader,
  InfoCard,
  StatusBadge,
  SummaryCard,
} from "@/components/reurb";

import {
  api,
  clearToken,
  getStoredToken,
  setAuthToken,
} from "@/lib/api";

import {
  formatCpf,
  formatPhone,
  getApiErrorMessage,
  normalizeLabel,
} from "@/lib/reurb";

type ProjectDocument = {
  id: string;
  project_id: string;

  lot_id: string | null;
  seal_id: string | null;
  social_registration_id: string | null;

  seal_code: string;
  document_type: string;
  file_path: string;

  original_filename: string | null;
  stored_filename: string | null;
  mime_type: string | null;
  file_size_bytes: number | null;

  notes: string | null;
  validated: boolean;

  document_status: string | null;
  validation_notes: string | null;
  validated_at: string | null;
  validated_by_user_id: string | null;
};

type DocumentFolderDetail = {
  seal_id: string;
  seal_code: string;

  lot_id: string | null;
  lot_code: string | null;

  responsible_name: string | null;
  responsible_cpf: string | null;
  phone: string | null;

  documents_count: number;
  validated_count: number;
  pending_count: number;
  rejected_count: number;

  images_count: number;
  files_count: number;

  documents: ProjectDocument[];
};

type FilterStatus =
  | "todos"
  | "pendente"
  | "validado"
  | "rejeitado";

function getDocumentFilename(
  document: ProjectDocument,
): string {
  return (
    document.original_filename?.trim() ||
    document.stored_filename?.trim() ||
    document.file_path?.split("/").pop() ||
    `documento-${document.id}`
  );
}

function isImageDocument(
  document: ProjectDocument,
): boolean {
  const mime = document.mime_type?.toLowerCase() ?? "";
  const filename = getDocumentFilename(document).toLowerCase();

  return (
    mime.startsWith("image/") ||
    /\.(jpg|jpeg|png|webp|gif|bmp|tif|tiff)$/.test(
      filename,
    )
  );
}

function formatBytes(
  value: number | null | undefined,
): string {
  if (value === null || value === undefined) return "-";

  if (value < 1024) return `${value} B`;

  if (value < 1024 * 1024) {
    return `${(value / 1024).toFixed(1)} KB`;
  }

  return `${(value / (1024 * 1024)).toFixed(1)} MB`;
}

function getFilenameFromContentDisposition(
  value: unknown,
): string | null {
  if (typeof value !== "string") return null;

  const utf8Match = value.match(
    /filename\*=UTF-8''([^;]+)/i,
  );

  if (utf8Match?.[1]) {
    try {
      return decodeURIComponent(
        utf8Match[1].replaceAll('"', "").trim(),
      );
    } catch {
      return utf8Match[1]
        .replaceAll('"', "")
        .trim();
    }
  }

  const normalMatch = value.match(
    /filename="?([^"]+)"?/i,
  );

  return normalMatch?.[1]
    ? normalMatch[1].replaceAll('"', "").trim()
    : null;
}

export default function DocumentFolderPage() {
  const params = useParams<{
    id: string;
    sealId: string;
  }>();

  const router = useRouter();

  const projectId = params.id;
  const sealId = params.sealId;

  const [folder, setFolder] =
    useState<DocumentFolderDetail | null>(null);

  const [loading, setLoading] = useState(true);
  const [actionId, setActionId] =
    useState<string | null>(null);

  const [filter, setFilter] =
    useState<FilterStatus>("todos");

  useEffect(() => {
    const timer = window.setTimeout(() => {
      void load();
    }, 0);

    return () => window.clearTimeout(timer);

    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [projectId, sealId]);

  async function load() {
    const token = getStoredToken();

    if (!token) {
      router.push("/login");
      return;
    }

    setAuthToken(token);
    setLoading(true);

    try {
      const response =
        await api.get<DocumentFolderDetail>(
          `/projects/${projectId}/document-folders/${sealId}`,
        );

      setFolder(response.data);
    } catch (error) {
      const status = (
        error as { response?: { status?: number } }
      ).response?.status;

      if (status === 401 || status === 403) {
        clearToken();
        router.push("/login");
        return;
      }

      window.alert(
        getApiErrorMessage(
          error,
          "Não foi possível carregar a pasta documental.",
        ),
      );
    } finally {
      setLoading(false);
    }
  }

  async function downloadDocument(
    document: ProjectDocument,
  ) {
    try {
      setActionId(document.id);

      const response = await api.get(
        `/projects/${projectId}/documents/${document.id}/file`,
        {
          responseType: "blob",
        },
      );

      const filename =
        getFilenameFromContentDisposition(
          response.headers?.["content-disposition"],
        ) || getDocumentFilename(document);

      const contentType =
        typeof response.headers?.["content-type"] ===
        "string"
          ? response.headers["content-type"]
          : document.mime_type ||
            "application/octet-stream";

      const blob = new Blob([response.data], {
        type: contentType,
      });

      const url = URL.createObjectURL(blob);

      const anchor =
        window.document.createElement("a");

      anchor.href = url;
      anchor.download = filename;

      window.document.body.appendChild(anchor);

      anchor.click();
      anchor.remove();

      window.setTimeout(
        () => URL.revokeObjectURL(url),
        30000,
      );
    } catch (error) {
      window.alert(
        getApiErrorMessage(
          error,
          "Não foi possível recuperar o arquivo.",
        ),
      );
    } finally {
      setActionId(null);
    }
  }

  async function setValidated(
    document: ProjectDocument,
    validated: boolean,
  ) {
    try {
      setActionId(document.id);

      await api.patch(
        `/projects/${projectId}/documents/${document.id}/validate`,
        {
          validated,
        },
      );

      await load();
    } catch (error) {
      window.alert(
        getApiErrorMessage(
          error,
          "Não foi possível atualizar a validação.",
        ),
      );
    } finally {
      setActionId(null);
    }
  }

  async function deleteDocument(
    document: ProjectDocument,
  ) {
    const confirmed = window.confirm(
      `Excluir o documento "${getDocumentFilename(document)}"?\n\nEssa ação não poderá ser desfeita.`,
    );

    if (!confirmed) return;

    try {
      setActionId(document.id);

      await api.delete(
        `/projects/${projectId}/documents/${document.id}`,
      );

      await load();
    } catch (error) {
      window.alert(
        getApiErrorMessage(
          error,
          "Não foi possível excluir o documento.",
        ),
      );
    } finally {
      setActionId(null);
    }
  }

  const filteredDocuments = useMemo(() => {
    const documents = folder?.documents ?? [];

    if (filter === "todos") return documents;

    if (filter === "validado") {
      return documents.filter(
        (document) => document.validated,
      );
    }

    if (filter === "pendente") {
      return documents.filter(
        (document) =>
          !document.validated &&
          !["rejeitado", "reprovado"].includes(
            (
              document.document_status ?? ""
            ).toLowerCase(),
          ),
      );
    }

    return documents.filter((document) =>
      ["rejeitado", "reprovado"].includes(
        (
          document.document_status ?? ""
        ).toLowerCase(),
      ),
    );
  }, [folder, filter]);

  return (
    <main className="min-h-screen bg-slate-50 text-slate-950">
      <EntityPageHeader
        eyebrow="Pasta documental"
        title={
          folder
            ? `Selagem ${folder.seal_code}`
            : "Documentos da selagem"
        }
        description="Conferência individual dos documentos vinculados ao atendimento, preservando o vínculo com cidadão, selagem e lote."
        context={
          folder?.responsible_name
            ? `${folder.responsible_name} · CPF ${formatCpf(folder.responsible_cpf)}`
            : null
        }
        backAction={
          <button
            type="button"
            onClick={() =>
              router.push(
                `/admin/projetos/${projectId}/documentos`,
              )
            }
            className="inline-flex w-fit items-center gap-2 rounded-2xl border border-slate-200 bg-white px-4 py-2 text-sm font-semibold text-slate-700 shadow-sm transition hover:bg-slate-50"
          >
            <ArrowLeft className="h-4 w-4" />
            Voltar às pastas
          </button>
        }
        actions={
          <button
            type="button"
            disabled={loading}
            onClick={() => void load()}
            className="inline-flex items-center gap-2 rounded-2xl border border-slate-200 bg-white px-4 py-3 text-sm font-black text-slate-700 disabled:opacity-50"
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

      <section className="mx-auto max-w-7xl space-y-6 px-6 py-8">
        {loading && !folder ? (
          <div className="rounded-[2rem] bg-white p-12 text-center shadow-sm">
            <Loader2 className="mx-auto h-10 w-10 animate-spin text-green-700" />
            <p className="mt-4 font-bold text-slate-600">
              Carregando pasta documental...
            </p>
          </div>
        ) : folder ? (
          <>
            <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
              <SummaryCard
                icon={<FileText className="h-7 w-7" />}
                title="Documentos"
                value={folder.documents_count}
              />

              <SummaryCard
                icon={<BadgeCheck className="h-7 w-7" />}
                title="Validados"
                value={folder.validated_count}
              />

              <SummaryCard
                icon={<AlertTriangle className="h-7 w-7" />}
                title="Pendentes"
                value={folder.pending_count}
              />

              <SummaryCard
                icon={<ImageIcon className="h-7 w-7" />}
                title="Imagens"
                value={folder.images_count}
              />
            </div>

            <EntityDetailSection
              title="Contexto cadastral"
              description="Identificação administrativa associada à pasta."
              icon={<User className="h-5 w-5" />}
            >
              <div className="grid gap-3 md:grid-cols-2 xl:grid-cols-4">
                <InfoCard
                  title="Selagem"
                  value={folder.seal_code}
                />

                <InfoCard
                  title="Lote"
                  value={
                    folder.lot_code ||
                    "Sem vínculo"
                  }
                />

                <InfoCard
                  title="Responsável"
                  value={
                    folder.responsible_name ||
                    "Não identificado"
                  }
                />

                <InfoCard
                  title="CPF"
                  value={formatCpf(
                    folder.responsible_cpf,
                  )}
                />

                <InfoCard
                  title="Telefone"
                  value={formatPhone(folder.phone)}
                />
              </div>
            </EntityDetailSection>

            <EntityDetailSection
              title="Documentos"
              description="Abra, valide, retorne para pendência ou exclua documentos desta selagem."
              icon={<FileText className="h-5 w-5" />}
              actions={
                <select
                  value={filter}
                  onChange={(event) =>
                    setFilter(
                      event.target
                        .value as FilterStatus,
                    )
                  }
                  className="rounded-2xl border border-slate-200 bg-white px-4 py-2 text-sm font-bold text-slate-700"
                >
                  <option value="todos">
                    Todos
                  </option>
                  <option value="pendente">
                    Pendentes
                  </option>
                  <option value="validado">
                    Validados
                  </option>
                  <option value="rejeitado">
                    Rejeitados
                  </option>
                </select>
              }
            >
              {filteredDocuments.length === 0 ? (
                <EmptyState
                  icon={
                    <FileText className="h-12 w-12" />
                  }
                  title="Nenhum documento neste filtro"
                  description="A pasta existe, mas não há documentos correspondentes ao status selecionado."
                />
              ) : (
                <div className="grid gap-3">
                  {filteredDocuments.map(
                    (document) => {
                      const busy =
                        actionId === document.id;

                      const rejected = [
                        "rejeitado",
                        "reprovado",
                      ].includes(
                        (
                          document.document_status ??
                          ""
                        ).toLowerCase(),
                      );

                      return (
                        <article
                          key={document.id}
                          className="rounded-2xl border border-slate-200 bg-slate-50 p-4"
                        >
                          <div className="flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
                            <div className="flex min-w-0 items-start gap-3">
                              <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-2xl bg-white text-green-700">
                                {isImageDocument(
                                  document,
                                ) ? (
                                  <ImageIcon className="h-6 w-6" />
                                ) : (
                                  <FileText className="h-6 w-6" />
                                )}
                              </div>

                              <div className="min-w-0">
                                <div className="flex flex-wrap items-center gap-2">
                                  <p className="break-all font-black text-slate-950">
                                    {getDocumentFilename(
                                      document,
                                    )}
                                  </p>

                                  <StatusBadge
                                    value={
                                      document.document_status ||
                                      (document.validated
                                        ? "validado"
                                        : "pendente")
                                    }
                                    tone={
                                      document.validated
                                        ? "green"
                                        : rejected
                                          ? "red"
                                          : "amber"
                                    }
                                  />
                                </div>

                                <p className="mt-1 text-sm font-semibold text-slate-500">
                                  {normalizeLabel(
                                    document.document_type,
                                  )}{" "}
                                  ·{" "}
                                  {formatBytes(
                                    document.file_size_bytes,
                                  )}
                                </p>

                                {document.notes ? (
                                  <p className="mt-2 text-xs font-semibold text-slate-500">
                                    {document.notes}
                                  </p>
                                ) : null}

                                {document.validation_notes ? (
                                  <p className="mt-1 text-xs font-semibold text-slate-500">
                                    Análise:{" "}
                                    {
                                      document.validation_notes
                                    }
                                  </p>
                                ) : null}
                              </div>
                            </div>

                            <div className="flex flex-wrap gap-2 lg:justify-end">
                              <button
                                type="button"
                                disabled={busy}
                                onClick={() =>
                                  void downloadDocument(
                                    document,
                                  )
                                }
                                className="inline-flex items-center gap-2 rounded-xl border border-slate-200 bg-white px-3 py-2 text-xs font-black text-slate-700 disabled:opacity-50"
                              >
                                {busy ? (
                                  <Loader2 className="h-4 w-4 animate-spin" />
                                ) : (
                                  <Download className="h-4 w-4" />
                                )}
                                Abrir / baixar
                              </button>

                              {!document.validated ? (
                                <button
                                  type="button"
                                  disabled={busy}
                                  onClick={() =>
                                    void setValidated(
                                      document,
                                      true,
                                    )
                                  }
                                  className="inline-flex items-center gap-2 rounded-xl bg-green-700 px-3 py-2 text-xs font-black text-white disabled:opacity-50"
                                >
                                  <BadgeCheck className="h-4 w-4" />
                                  Validar
                                </button>
                              ) : (
                                <button
                                  type="button"
                                  disabled={busy}
                                  onClick={() =>
                                    void setValidated(
                                      document,
                                      false,
                                    )
                                  }
                                  className="inline-flex items-center gap-2 rounded-xl border border-amber-200 bg-amber-50 px-3 py-2 text-xs font-black text-amber-800 disabled:opacity-50"
                                >
                                  <AlertTriangle className="h-4 w-4" />
                                  Voltar a pendente
                                </button>
                              )}

                              <button
                                type="button"
                                disabled={busy}
                                onClick={() =>
                                  void deleteDocument(
                                    document,
                                  )
                                }
                                className="inline-flex items-center gap-2 rounded-xl border border-red-200 bg-white px-3 py-2 text-xs font-black text-red-700 disabled:opacity-50"
                              >
                                <Trash2 className="h-4 w-4" />
                                Excluir
                              </button>
                            </div>
                          </div>
                        </article>
                      );
                    },
                  )}
                </div>
              )}
            </EntityDetailSection>
          </>
        ) : (
          <EmptyState
            icon={<FolderOpenFallback />}
            title="Pasta não encontrada"
            description="Não foi possível localizar a selagem solicitada."
          />
        )}
      </section>
    </main>
  );
}

function FolderOpenFallback() {
  return <FileText className="h-12 w-12" />;
}
'''


def main() -> None:
    print("=" * 62)
    print("BIOME REURB - FASE 2B / DOCUMENTOS POR SELAGEM")
    print("=" * 62)

    if not LIST_PAGE.exists():
        raise SystemExit(
            f"ERRO: página original não encontrada: {LIST_PAGE}"
        )

    current = LIST_PAGE.read_text(encoding="utf-8")

    expected_markers = [
        'api.get<ProjectDocument[]>(`/projects/${projectId}/documents`)',
        "Conferência documental",
    ]

    for marker in expected_markers:
        if marker not in current:
            raise SystemExit(
                f"ERRO: estrutura inesperada da página antiga. "
                f"Marcador ausente: {marker}"
            )

    backup(LIST_PAGE)

    DETAIL_PAGE.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    backup(DETAIL_PAGE)

    LIST_PAGE.write_text(
        LIST_CONTENT.rstrip() + "\n",
        encoding="utf-8",
    )

    DETAIL_PAGE.write_text(
        DETAIL_CONTENT.rstrip() + "\n",
        encoding="utf-8",
    )

    print(f"[WRITE] {LIST_PAGE.relative_to(ROOT)}")
    print(f"[WRITE] {DETAIL_PAGE.relative_to(ROOT)}")
    print()
    print("FASE 2B aplicada com sucesso.")


if __name__ == "__main__":
    main()
