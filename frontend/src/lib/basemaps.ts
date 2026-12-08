import type * as Leaflet from "leaflet";

import { api } from "@/lib/api";

/*
 * Mapas de fundo compartilhados pelo mapa do núcleo e pela tela do lote.
 *
 * - Google (Map Tiles API oficial) só quando houver chave no build:
 *   NEXT_PUBLIC_GOOGLE_MAPS_API_KEY. Cada tipo de mapa pede uma sessão.
 * - Esri como alternativa sem chave. Acima do zoom 17 a Esri não tem
 *   imagem em boa parte do Amapá ("Map data not yet available"), então
 *   o Leaflet amplia o último zoom disponível.
 * - A CARTO saiu: passou a exigir chave ("API KEY REQUIRED" sobre o mapa).
 */
export async function createBaseLayers(L: typeof Leaflet): Promise<{
  layers: Record<string, Leaflet.TileLayer>;
  defaultLayer: Leaflet.TileLayer;
}> {
  const layers: Record<string, Leaflet.TileLayer> = {};
  const googleKey = process.env.NEXT_PUBLIC_GOOGLE_MAPS_API_KEY;

  if (googleKey) {
    const googleTypes: Array<[string, Record<string, unknown>]> = [
      ["Google Satélite", { mapType: "satellite" }],
      [
        "Google Híbrido",
        { mapType: "satellite", layerTypes: ["layerRoadmap"] },
      ],
      ["Google Mapa", { mapType: "roadmap" }],
    ];

    await Promise.all(
      googleTypes.map(async ([label, options]) => {
        try {
          const response = await fetch(
            `https://tile.googleapis.com/v1/createSession?key=${googleKey}`,
            {
              method: "POST",
              headers: { "Content-Type": "application/json" },
              body: JSON.stringify({
                ...options,
                language: "pt-BR",
                region: "BR",
              }),
            },
          );

          if (!response.ok) {
            console.warn(
              "Google Map Tiles: sessão recusada",
              response.status,
              await response.text(),
            );
            return;
          }

          const { session } = (await response.json()) as { session: string };

          layers[label] = L.tileLayer(
            `https://tile.googleapis.com/v1/2dtiles/{z}/{x}/{y}?session=${session}&key=${googleKey}`,
            {
              maxZoom: 22,
              maxNativeZoom: 21,
              attribution: "Imagens &copy; Google",
            },
          );
        } catch (error) {
          console.warn("Google Map Tiles indisponível", error);
        }
      }),
    );
  }

  const ordered: Record<string, Leaflet.TileLayer> = {};
  for (const label of ["Google Satélite", "Google Híbrido", "Google Mapa"]) {
    if (layers[label]) ordered[label] = layers[label];
  }

  const claroTecnico = L.tileLayer(
    "https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Light_Gray_Base/MapServer/tile/{z}/{y}/{x}",
    { maxZoom: 22, maxNativeZoom: 16, attribution: "Tiles &copy; Esri" },
  );
  ordered["Claro técnico"] = claroTecnico;
  ordered["Mapa padrão"] = L.tileLayer(
    "https://{s}.tile.openstreetmap.fr/hot/{z}/{x}/{y}.png",
    {
      subdomains: "abc",
      maxZoom: 22,
      maxNativeZoom: 19,
      attribution: "&copy; OpenStreetMap Humanitarian",
    },
  );
  ordered["Satélite Esri"] = L.tileLayer(
    "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
    { maxZoom: 22, maxNativeZoom: 17, attribution: "Tiles &copy; Esri" },
  );

  return {
    layers: ordered,
    defaultLayer: ordered["Google Satélite"] ?? claroTecnico,
  };
}

type ActiveOrthomosaic = {
  id: string;
  min_lon: number | null;
  min_lat: number | null;
  max_lon: number | null;
  max_lat: number | null;
};

/*
 * Ortomosaico ativo do projeto como camada sobre o mapa de fundo.
 * Devolve null quando o projeto não tem ortomosaico ou ele não tem limites.
 */
export async function loadActiveOrthomosaicLayer(
  L: typeof Leaflet,
  projectId: string,
): Promise<Leaflet.ImageOverlay | null> {
  try {
    const { data: item } = await api.get<ActiveOrthomosaic | null>(
      `/projects/${projectId}/orthomosaic`,
    );

    if (
      !item ||
      item.min_lat === null ||
      item.min_lon === null ||
      item.max_lat === null ||
      item.max_lon === null
    ) {
      return null;
    }

    const preview = await api.get(
      `/projects/${projectId}/orthomosaic/${item.id}/preview.png`,
      { responseType: "blob" },
    );

    const url = URL.createObjectURL(
      new Blob([preview.data], { type: "image/png" }),
    );

    const overlay = L.imageOverlay(
      url,
      [
        [item.min_lat, item.min_lon],
        [item.max_lat, item.max_lon],
      ],
      { opacity: 0.95, interactive: false },
    );

    overlay.on("remove", () => URL.revokeObjectURL(url));

    return overlay;
  } catch (error) {
    console.warn("Ortomosaico do projeto indisponível", error);
    return null;
  }
}
