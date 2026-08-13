export function projectBasePath(projectId: string) {
  return `/admin/projetos/${projectId}`;
}

export function projectLotPath(projectId: string, lotId: string) {
  return `${projectBasePath(projectId)}/lotes/${lotId}`;
}

export function projectSealPath(projectId: string, sealId: string) {
  return `${projectBasePath(projectId)}/selagens/${sealId}`;
}

export function projectSocialPath(projectId: string, socialId: string) {
  return `${projectBasePath(projectId)}/sociais/${socialId}`;
}

export function projectPhysicalPath(projectId: string, physicalId: string) {
  return `${projectBasePath(projectId)}/fisicos/${physicalId}`;
}

export function projectDocumentsPath(projectId: string, sealId?: string) {
  const base = `${projectBasePath(projectId)}/documentos`;

  return sealId ? `${base}/${sealId}` : base;
}
