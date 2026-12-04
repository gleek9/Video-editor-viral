import React, { useMemo } from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";

const FONT = "'Montserrat', 'Inter', 'Segoe UI', system-ui, -apple-system, sans-serif";

export interface PalabraShort {
  palabra: string;
  inicio: number;
  fin: number;
}

export interface TikTokSubtitlesProps {
  palabras: PalabraShort[];
  acento?: string;
  colorTexto?: string;
  posicionY?: number;
  maxPalabrasGrupo?: number;
  mayusculas?: boolean;
  estilo?: "contorno" | "pill" | "minimal";
  tamanoTexto?: number;
}

interface GrupoSubtitulo {
  palabras: PalabraShort[];
  inicio: number;
  fin: number;
}

function esDatoClave(palabra: string): boolean {
  return /\d/.test(palabra) || /^(fps|hz|vrr|ram|vram|oled|ips|aaa|z2|switch|xbox|watt|watts|horas)$/i.test(palabra.replace(/[.,?!:;]/g, ""));
}

function agruparPalabras(palabras: PalabraShort[], maxPalabras = 3): GrupoSubtitulo[] {
  const grupos: GrupoSubtitulo[] = [];
  let i = 0;

  while (i < palabras.length) {
    const actual: PalabraShort[] = [palabras[i]];
    let chars = palabras[i].palabra.length;
    let j = i + 1;

    while (j < palabras.length && actual.length < maxPalabras) {
      const prev = palabras[j - 1];
      const sig = palabras[j];
      const terminaFrase = /[.,?!:;…]$/.test(prev.palabra);
      const pausaLarga = sig.inicio - prev.fin > 0.35;
      const cabe = chars + 1 + sig.palabra.length <= 18;
      if (terminaFrase || pausaLarga || !cabe) break;
      actual.push(sig);
      chars += 1 + sig.palabra.length;
      j++;
    }

    grupos.push({
      palabras: actual,
      inicio: actual[0].inicio,
      fin: actual[actual.length - 1].fin,
    });
    i = j;
  }

  return grupos;
}

export const TikTokSubtitles: React.FC<TikTokSubtitlesProps> = ({
  palabras = [],
  acento = "#facc15",
  colorTexto = "#f8fafc",
  posicionY,
  maxPalabrasGrupo = 3,
  mayusculas = true,
  estilo = "contorno",
  tamanoTexto,
}) => {
  const frame = useCurrentFrame();
  const { fps, height, width } = useVideoConfig();
  const esVertical = height > width;
  const tiempo = frame / fps;
  const esMinimal = estilo === "minimal";

  const grupos = useMemo(
    () => agruparPalabras(palabras, maxPalabrasGrupo),
    [palabras, maxPalabrasGrupo]
  );

  if (grupos.length === 0) return null;

  const activoIdx = grupos.findIndex((g, idx) => {
    const sigIni = idx < grupos.length - 1 ? grupos[idx + 1].inicio : g.fin + 0.45;
    return tiempo >= g.inicio - 0.04 && tiempo < Math.min(sigIni - 0.01, g.fin + 0.45);
  });

  if (activoIdx === -1) return null;
  const grupo = grupos[activoIdx];

  const edadGrupoFrames = Math.max(0, (tiempo - (grupo.inicio - 0.04)) * fps);
  const popGrupo = spring({
    frame: edadGrupoFrames,
    fps,
    config: { damping: 18, stiffness: 260, mass: 0.6 },
  });
  const escalaGrupo = esMinimal ? 1 : interpolate(popGrupo, [0, 1], [0.88, 1]);
  const opacidadGrupo = esMinimal
    ? interpolate(edadGrupoFrames, [0, 3], [0.35, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })
    : 1;
  const topPx = posicionY ?? (esVertical ? Math.round(height * (esMinimal ? 0.76 : 0.72)) : Math.round(height * (esMinimal ? 0.88 : 0.8)));

  return (
    <AbsoluteFill style={{ backgroundColor: "transparent", alignItems: "center", pointerEvents: "none" }}>
      <div
        style={{
          position: "absolute",
          top: topPx,
          left: esVertical ? 56 : 120,
          right: esVertical ? 56 : 120,
          display: "flex",
          flexWrap: "wrap",
          justifyContent: "center",
          alignItems: "center",
          gap: esMinimal
            ? esVertical
              ? "4px 9px"
              : "4px 8px"
            : esVertical
              ? "8px 16px"
              : "6px 14px",
          opacity: opacidadGrupo,
          transform: `translateY(-50%) scale(${escalaGrupo})`,
          textAlign: "center",
        }}
      >
        {grupo.palabras.map((p, idx) => {
          const esActual = tiempo >= p.inicio - 0.03 && tiempo <= p.fin + 0.06;
          const esClave = esDatoClave(p.palabra);
          const edadPalabra = Math.max(0, (tiempo - (p.inicio - 0.03)) * fps);
          const factorPop = esClave ? 1.13 : 1.08;
          const popPalabra =
            !esMinimal && esActual
              ? interpolate(edadPalabra, [0, 4], [1.0, factorPop], {
                  extrapolateLeft: "clamp",
                  extrapolateRight: "clamp",
                })
              : 1;
          const texto = mayusculas ? p.palabra.toUpperCase() : p.palabra;
          const usarPill = estilo === "pill" && esActual;
          const fontSize = esMinimal
            ? (tamanoTexto ?? (esVertical ? 47 : 42))
            : esVertical
              ? esClave
                ? 70
                : 64
              : 54;

          return (
            <span
              key={`${activoIdx}-${idx}`}
              style={{
                display: "inline-block",
                fontFamily: FONT,
                fontWeight: esMinimal ? 500 : 900,
                fontSize,
                lineHeight: 1.15,
                letterSpacing: esMinimal ? -0.2 : -1.2,
                color: usarPill ? "#090b10" : esActual ? acento : colorTexto,
                backgroundColor: usarPill ? acento : "transparent",
                borderRadius: usarPill ? 12 : 0,
                padding: usarPill ? "4px 14px" : "0",
                transform: `scale(${popPalabra})`,
                WebkitTextStroke:
                  esMinimal || usarPill ? undefined : esVertical ? "12px #090b10" : "9px #090b10",
                paintOrder: esMinimal || usarPill ? undefined : "stroke fill",
                textShadow: esMinimal
                  ? "0 2px 10px rgba(0, 0, 0, 0.78)"
                  : usarPill
                    ? undefined
                    : "0 6px 14px rgba(0, 0, 0, 0.72)",
              }}
            >
              {texto}
            </span>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};
