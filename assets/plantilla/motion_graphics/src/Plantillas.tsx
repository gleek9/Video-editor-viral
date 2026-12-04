import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";

const FONT = "'Inter', 'Segoe UI', system-ui, -apple-system, sans-serif";

function useEntradaSalida(durSalidaFrames = 12) {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();

  const entrada = spring({
    frame,
    fps,
    config: { damping: 24, stiffness: 140, mass: 0.8 },
  });

  const salida = interpolate(
    frame,
    [Math.max(0, durationInFrames - durSalidaFrames), durationInFrames],
    [1, 0],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );

  return { entrada, salida, alpha: Math.min(entrada, salida) };
}

const SURFACE: React.CSSProperties = {
  background: "rgba(10, 12, 16, 0.72)",
  border: "1px solid rgba(255, 255, 255, 0.12)",
  backdropFilter: "blur(18px)",
  boxShadow: "0 12px 32px rgba(0, 0, 0, 0.35)",
};

export interface LowerThirdProps {
  titulo: string;
  subtitulo?: string;
  acento?: string;
}

export const LowerThird: React.FC<LowerThirdProps> = ({
  titulo,
  subtitulo = "",
  acento = "#e2e8f0",
}) => {
  const { width, height } = useVideoConfig();
  const esVertical = height > width;
  const { entrada, alpha } = useEntradaSalida();
  const y = interpolate(entrada, [0, 1], [18, 0]);

  return (
    <AbsoluteFill
      style={{
        backgroundColor: "transparent",
        justifyContent: "flex-end",
        padding: esVertical ? "0 110px 300px 56px" : "0 0 72px 72px",
      }}
    >
      <div
        style={{
          display: "inline-flex",
          alignItems: "center",
          gap: 16,
          opacity: alpha,
          transform: `translateY(${y}px)`,
          maxWidth: esVertical ? "100%" : "56%",
          ...SURFACE,
          borderRadius: 12,
          padding: esVertical ? "18px 26px" : "14px 24px",
        }}
      >
        <div
          style={{
            width: 3,
            alignSelf: "stretch",
            borderRadius: 2,
            backgroundColor: acento,
            opacity: 0.9,
          }}
        />
        <div>
          <div
            style={{
              fontFamily: FONT,
              fontSize: 32,
              fontWeight: 600,
              letterSpacing: -0.4,
              color: "#f8fafc",
              lineHeight: 1.15,
            }}
          >
            {titulo}
          </div>
          {subtitulo ? (
            <div
              style={{
                fontFamily: FONT,
                fontSize: 19,
                fontWeight: 400,
                color: "#94a3b8",
                marginTop: 4,
              }}
            >
              {subtitulo}
            </div>
          ) : null}
        </div>
      </div>
    </AbsoluteFill>
  );
};

export interface CalloutBadgeProps {
  texto: string;
  etiqueta?: string;
  acento?: string;
  posicion?: "arriba-izq" | "arriba-der" | "centro" | "abajo";
}

export const CalloutBadge: React.FC<CalloutBadgeProps> = ({
  texto,
  etiqueta = "",
  acento = "#e2e8f0",
  posicion = "arriba-der",
}) => {
  const { width, height } = useVideoConfig();
  const esVertical = height > width;
  const { entrada, alpha } = useEntradaSalida();
  const y = interpolate(entrada, [0, 1], [12, 0]);

  const alignStyle: React.CSSProperties =
    posicion === "arriba-izq"
      ? {
          justifyContent: "flex-start",
          alignItems: "flex-start",
          padding: esVertical ? "190px 56px" : "64px 72px",
        }
      : posicion === "arriba-der"
        ? {
            justifyContent: "flex-start",
            alignItems: esVertical ? "center" : "flex-end",
            padding: esVertical ? "190px 56px" : "64px 72px",
          }
        : posicion === "abajo"
          ? {
              justifyContent: "flex-end",
              alignItems: "center",
              padding: esVertical ? "0 56px 310px 56px" : "0 0 88px 0",
            }
          : { justifyContent: "center", alignItems: "center", padding: esVertical ? "0 56px" : undefined };

  return (
    <AbsoluteFill style={{ backgroundColor: "transparent", ...alignStyle }}>
      <div
        style={{
          opacity: alpha,
          transform: `translateY(${y}px)`,
          ...SURFACE,
          borderRadius: 12,
          padding: "14px 24px",
          textAlign: "left",
        }}
      >
        {etiqueta ? (
          <div
            style={{
              fontFamily: FONT,
              fontSize: 14,
              fontWeight: 500,
              letterSpacing: 1.2,
              textTransform: "uppercase",
              color: "#94a3b8",
              marginBottom: 4,
            }}
          >
            <span style={{ color: acento, marginRight: 6 }}>●</span>
            {etiqueta}
          </div>
        ) : null}
        <div
          style={{
            fontFamily: FONT,
            fontSize: 34,
            fontWeight: 600,
            letterSpacing: -0.5,
            color: "#f8fafc",
            lineHeight: 1.1,
          }}
        >
          {texto}
        </div>
      </div>
    </AbsoluteFill>
  );
};

export interface SpecItem {
  clave: string;
  valor: string;
}

export interface SpecCardProps {
  titulo: string;
  items: SpecItem[];
  acento?: string;
}

export const SpecCard: React.FC<SpecCardProps> = ({
  titulo,
  items,
  acento = "#e2e8f0",
}) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const esVertical = height > width;
  const { entrada, alpha } = useEntradaSalida();
  const y = interpolate(entrada, [0, 1], [20, 0]);

  return (
    <AbsoluteFill
      style={{
        backgroundColor: "transparent",
        justifyContent: esVertical ? "flex-end" : "center",
        alignItems: esVertical ? "center" : "flex-end",
        padding: esVertical ? "0 56px 300px 56px" : "0 72px 0 0",
      }}
    >
      <div
        style={{
          width: esVertical ? "100%" : 440,
          maxWidth: esVertical ? 880 : 440,
          opacity: alpha,
          transform: `translateY(${y}px)`,
          ...SURFACE,
          borderRadius: 14,
          padding: esVertical ? "26px 30px" : "22px 26px",
        }}
      >
        <div
          style={{
            fontFamily: FONT,
            fontSize: 22,
            fontWeight: 600,
            letterSpacing: -0.3,
            color: "#f8fafc",
            paddingBottom: 12,
            borderBottom: "1px solid rgba(255,255,255,0.1)",
            marginBottom: 10,
            display: "flex",
            alignItems: "center",
            gap: 10,
          }}
        >
          <span style={{ width: 8, height: 8, borderRadius: 99, backgroundColor: acento, display: "inline-block" }} />
          {titulo}
        </div>
        <div style={{ display: "flex", flexDirection: "column" }}>
          {items.map((item, idx) => {
            const p = spring({
              frame: Math.max(0, frame - idx * 3),
              fps,
              config: { damping: 24, stiffness: 150 },
            });
            return (
              <div
                key={idx}
                style={{
                  opacity: p,
                  display: "flex",
                  justifyContent: "space-between",
                  alignItems: "baseline",
                  padding: "10px 0",
                  borderBottom: idx < items.length - 1 ? "1px solid rgba(255,255,255,0.06)" : "none",
                }}
              >
                <span style={{ fontFamily: FONT, fontSize: 18, fontWeight: 400, color: "#94a3b8" }}>{item.clave}</span>
                <span style={{ fontFamily: FONT, fontSize: 20, fontWeight: 600, color: "#f8fafc" }}>{item.valor}</span>
              </div>
            );
          })}
        </div>
      </div>
    </AbsoluteFill>
  );
};

export interface VersusCardProps {
  izqTitulo: string;
  izqDato: string;
  derTitulo: string;
  derDato: string;
  acentoIzq?: string;
  acentoDer?: string;
}

export const VersusCard: React.FC<VersusCardProps> = ({
  izqTitulo,
  izqDato,
  derTitulo,
  derDato,
  acentoIzq = "#94a3b8",
  acentoDer = "#38bdf8",
}) => {
  const { width, height } = useVideoConfig();
  const esVertical = height > width;
  const { entrada, alpha } = useEntradaSalida();
  const y = interpolate(entrada, [0, 1], [16, 0]);

  return (
    <AbsoluteFill
      style={{
        backgroundColor: "transparent",
        justifyContent: "flex-end",
        alignItems: "center",
        padding: esVertical ? "0 56px 300px 56px" : "0 0 72px 0",
      }}
    >
      <div
        style={{
          display: "flex",
          flexDirection: esVertical ? "column" : "row",
          alignItems: esVertical ? "stretch" : "center",
          width: esVertical ? "100%" : undefined,
          maxWidth: esVertical ? 880 : undefined,
          opacity: alpha,
          transform: `translateY(${y}px)`,
          ...SURFACE,
          borderRadius: 14,
          padding: esVertical ? "22px 28px" : "16px 28px",
          gap: esVertical ? 14 : 28,
        }}
      >
        <div style={{ minWidth: esVertical ? undefined : 230, textAlign: "left" }}>
          <div style={{ fontFamily: FONT, fontSize: esVertical ? 18 : 15, fontWeight: 500, color: acentoIzq, letterSpacing: 0.4 }}>
            {izqTitulo}
          </div>
          <div style={{ fontFamily: FONT, fontSize: esVertical ? 32 : 28, fontWeight: 600, color: "#f8fafc", marginTop: 3 }}>
            {izqDato}
          </div>
        </div>

        <div
          style={{
            width: esVertical ? "100%" : 1,
            height: esVertical ? 1 : 48,
            backgroundColor: "rgba(255,255,255,0.12)",
          }}
        />

        <div style={{ minWidth: esVertical ? undefined : 230, textAlign: "left" }}>
          <div style={{ fontFamily: FONT, fontSize: esVertical ? 18 : 15, fontWeight: 500, color: acentoDer, letterSpacing: 0.4 }}>
            {derTitulo}
          </div>
          <div style={{ fontFamily: FONT, fontSize: esVertical ? 32 : 28, fontWeight: 600, color: "#f8fafc", marginTop: 3 }}>
            {derDato}
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

export interface ChapterTitleProps {
  numero?: string;
  titulo: string;
  acento?: string;
}

export const ChapterTitle: React.FC<ChapterTitleProps> = ({
  numero = "",
  titulo,
  acento = "#e2e8f0",
}) => {
  const { width, height } = useVideoConfig();
  const esVertical = height > width;
  const { entrada, alpha } = useEntradaSalida();
  const y = interpolate(entrada, [0, 1], [16, 0]);

  return (
    <AbsoluteFill
      style={{
        backgroundColor: "transparent",
        justifyContent: "center",
        alignItems: "center",
        padding: esVertical ? "0 56px" : undefined,
      }}
    >
      <div
        style={{
          opacity: alpha,
          transform: `translateY(${y}px)`,
          ...SURFACE,
          borderRadius: 16,
          padding: esVertical ? "26px 36px" : "24px 44px",
          textAlign: "center",
          maxWidth: esVertical ? "92%" : "72%",
        }}
      >
        {numero ? (
          <div
            style={{
              fontFamily: FONT,
              fontSize: 15,
              fontWeight: 500,
              color: acento,
              letterSpacing: 2.2,
              textTransform: "uppercase",
              marginBottom: 8,
            }}
          >
            {numero}
          </div>
        ) : null}
        <div
          style={{
            fontFamily: FONT,
            fontSize: 44,
            fontWeight: 600,
            letterSpacing: -0.8,
            color: "#f8fafc",
            lineHeight: 1.15,
          }}
        >
          {titulo}
        </div>
      </div>
    </AbsoluteFill>
  );
};

export interface MinimalTitleCardProps {
  titulo: string;
  subtitulo?: string;
  fondo?: string;
  colorTexto?: string;
  acento?: string;
  transparente?: boolean;
}

export const MinimalTitleCard: React.FC<MinimalTitleCardProps> = ({
  titulo,
  subtitulo = "",
  fondo = "#f4f5f7",
  colorTexto = "#111827",
  acento = "#facc15",
  transparente = false,
}) => {
  const frame = useCurrentFrame();
  const { fps, width, height, durationInFrames } = useVideoConfig();
  const esVertical = height > width;
  const entrada = spring({
    frame,
    fps,
    config: { damping: 24, stiffness: 180, mass: 0.7 },
  });
  const salida = interpolate(
    frame,
    [Math.max(0, durationInFrames - 8), durationInFrames],
    [1, 0],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );
  const y = interpolate(entrada, [0, 1], [14, 0]);
  const alpha = Math.min(entrada, salida);

  return (
    <AbsoluteFill
      style={{
        backgroundColor: transparente ? "transparent" : fondo,
        justifyContent: "center",
        alignItems: "center",
        padding: esVertical ? "0 64px" : "0 140px",
      }}
    >
      <div
        style={{
          opacity: alpha,
          transform: `translateY(${y}px)`,
          textAlign: "center",
          maxWidth: esVertical ? "94%" : "78%",
        }}
      >
        {subtitulo ? (
          <div
            style={{
              fontFamily: FONT,
              fontSize: esVertical ? 29 : 26,
              fontWeight: 500,
              letterSpacing: 1.4,
              textTransform: "uppercase",
              color: transparente ? acento : "#6b7280",
              marginBottom: 14,
            }}
          >
            {subtitulo}
          </div>
        ) : null}
        <div
          style={{
            fontFamily: FONT,
            fontSize: esVertical ? 75 : 86,
            fontWeight: 700,
            letterSpacing: -1.8,
            lineHeight: 1.08,
            color: transparente ? "#f8fafc" : colorTexto,
            textShadow: transparente ? "0 4px 20px rgba(0,0,0,0.65)" : undefined,
          }}
        >
          {titulo}
        </div>
      </div>
    </AbsoluteFill>
  );
};

export interface MinimalCalloutProps {
  texto: string;
  subtexto?: string;
  posicion?: "arriba-izq" | "arriba-der" | "centro-izq" | "centro-der";
  acento?: string;
}

export const MinimalCallout: React.FC<MinimalCalloutProps> = ({
  texto,
  subtexto = "",
  posicion = "arriba-izq",
  acento = "#fde047",
}) => {
  const { width, height } = useVideoConfig();
  const esVertical = height > width;
  const { entrada, alpha } = useEntradaSalida(10);
  const y = interpolate(entrada, [0, 1], [12, 0]);

  const posStyle: React.CSSProperties =
    posicion === "arriba-der"
      ? { justifyContent: "flex-start", alignItems: "flex-end", textAlign: "right" }
      : posicion === "centro-izq"
        ? { justifyContent: "center", alignItems: "flex-start", textAlign: "left" }
        : posicion === "centro-der"
          ? { justifyContent: "center", alignItems: "flex-end", textAlign: "right" }
          : { justifyContent: "flex-start", alignItems: "flex-start", textAlign: "left" };

  return (
    <AbsoluteFill
      style={{
        backgroundColor: "transparent",
        padding: esVertical ? "220px 56px" : "96px 96px",
        ...posStyle,
      }}
    >
      <div
        style={{
          opacity: alpha,
          transform: `translateY(${y}px)`,
          maxWidth: esVertical ? "90%" : "54%",
        }}
      >
        <div
          style={{
            fontFamily: FONT,
            fontSize: esVertical ? 62 : 70,
            fontWeight: 700,
            letterSpacing: -1.5,
            lineHeight: 1.05,
            color: "#f8fafc",
            textShadow: "0 4px 18px rgba(0, 0, 0, 0.55)",
          }}
        >
          {texto}
        </div>
        {subtexto ? (
          <div
            style={{
              fontFamily: FONT,
              fontSize: 31,
              fontWeight: 500,
              letterSpacing: -0.2,
              color: acento,
              marginTop: 10,
              textShadow: "0 2px 10px rgba(0, 0, 0, 0.6)",
            }}
          >
            {subtexto}
          </div>
        ) : null}
      </div>
    </AbsoluteFill>
  );
};
