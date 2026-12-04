import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { evolvePath } from "@remotion/paths";
import {
  BatteryCharging,
  CheckCircle2,
  Clock,
  Cpu,
  Flame,
  Gamepad2,
  Monitor,
  Sparkles,
  TrendingUp,
  Zap,
} from "lucide-react";

const FONT = "'Inter', 'Segoe UI', system-ui, -apple-system, sans-serif";

export type IconoTech =
  | "cpu"
  | "battery"
  | "zap"
  | "monitor"
  | "gamepad"
  | "clock"
  | "flame"
  | "check"
  | "trend"
  | "sparkles";

export const TechIcon: React.FC<{
  nombre?: IconoTech;
  size?: number;
  color?: string;
}> = ({ nombre, size = 24, color = "#38bdf8" }) => {
  if (!nombre) return null;
  const props = { size, color, strokeWidth: 2.1 };
  switch (nombre) {
    case "cpu":
      return <Cpu {...props} />;
    case "battery":
      return <BatteryCharging {...props} />;
    case "zap":
      return <Zap {...props} />;
    case "monitor":
      return <Monitor {...props} />;
    case "gamepad":
      return <Gamepad2 {...props} />;
    case "clock":
      return <Clock {...props} />;
    case "flame":
      return <Flame {...props} />;
    case "check":
      return <CheckCircle2 {...props} />;
    case "trend":
      return <TrendingUp {...props} />;
    case "sparkles":
      return <Sparkles {...props} />;
    default:
      return null;
  }
};

function useAnimParallax(durSalida = 8) {
  const frame = useCurrentFrame();
  const { fps, durationInFrames, width, height } = useVideoConfig();
  const esVertical = height > width;
  const progreso = durationInFrames > 1 ? frame / (durationInFrames - 1) : 0;

  const entrada = spring({
    frame,
    fps,
    config: { damping: 20, stiffness: 170, mass: 0.75 },
  });

  const fadeIn = interpolate(frame, [0, 5], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const salida = interpolate(
    frame,
    [Math.max(0, durationInFrames - durSalida), durationInFrames],
    [1, 0],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );

  // Micro-movimiento continuo sutil para que nunca quede estático
  const flotarY = Math.sin((frame / fps) * Math.PI * 1.1) * 5;

  return {
    frame,
    fps,
    esVertical,
    progreso,
    entrada,
    flotarY,
    alpha: Math.min(fadeIn, salida),
  };
}

interface FondoParallaxProps {
  acento: string;
  progreso: number;
  opacidadFondo?: number;
  alpha: number;
}

const FondoCuadriculaParallax: React.FC<FondoParallaxProps> = ({
  acento,
  progreso,
  opacidadFondo = 0.96,
  alpha,
}) => {
  const driftX = interpolate(progreso, [0, 1], [-28, 28]);
  const driftY = interpolate(progreso, [0, 1], [22, -22]);
  const rotY = interpolate(progreso, [0, 1], [-4.5, 4.5]);
  const rotX = interpolate(progreso, [0, 1], [3.5, -2.5]);
  const zoomCam = interpolate(progreso, [0, 1], [1.0, 1.06]);

  return (
    <AbsoluteFill
      style={{
        opacity: alpha,
        backgroundColor: `rgba(7, 10, 16, ${opacidadFondo})`,
        overflow: "hidden",
      }}
    >
      {/* Brillo ambiental muy sutil del acento */}
      <div
        style={{
          position: "absolute",
          inset: "-20%",
          background: `radial-gradient(circle at ${50 + driftX * 0.25}% ${42 + driftY * 0.25}%, ${acento}24 0%, rgba(12, 17, 29, 0.4) 42%, rgba(7, 10, 16, 0) 72%)`,
          pointerEvents: "none",
        }}
      />

      {/* Capa 0 (Lejana): Cuadrícula de plano técnico en perspectiva */}
      <div
        style={{
          position: "absolute",
          inset: "-28%",
          transform: `perspective(1100px) rotateX(${rotX}deg) rotateY(${rotY}deg) translate3d(${driftX * 0.8}px, ${driftY * 0.8}px, -80px) scale(${zoomCam})`,
          backgroundImage: `
            linear-gradient(to right, rgba(255, 255, 255, 0.055) 1px, transparent 1px),
            linear-gradient(to bottom, rgba(255, 255, 255, 0.055) 1px, transparent 1px)
          `,
          backgroundSize: "96px 96px",
          maskImage: "radial-gradient(ellipse 85% 75% at 50% 50%, black 45%, transparent 100%)",
          WebkitMaskImage: "radial-gradient(ellipse 85% 75% at 50% 50%, black 45%, transparent 100%)",
        }}
      />

      {/* Capa 1 (Media): Sub-cuadrícula fina + puntos en nodos */}
      <div
        style={{
          position: "absolute",
          inset: "-28%",
          transform: `perspective(1100px) rotateX(${rotX * 1.15}deg) rotateY(${rotY * 1.15}deg) translate3d(${driftX * 1.75}px, ${driftY * 1.75}px, 20px) scale(${zoomCam * 1.02})`,
          backgroundImage: `
            linear-gradient(to right, rgba(255, 255, 255, 0.025) 1px, transparent 1px),
            linear-gradient(to bottom, rgba(255, 255, 255, 0.025) 1px, transparent 1px),
            radial-gradient(circle, ${acento}44 1.5px, transparent 1.5px)
          `,
          backgroundSize: "48px 48px, 48px 48px, 96px 96px",
          backgroundPosition: "0 0, 0 0, 0 0",
          maskImage: "radial-gradient(ellipse 80% 70% at 50% 50%, black 35%, transparent 95%)",
          WebkitMaskImage: "radial-gradient(ellipse 80% 70% at 50% 50%, black 35%, transparent 95%)",
        }}
      />

      {/* Viñeta sutil para contraste editorial */}
      <div
        style={{
          position: "absolute",
          inset: 0,
          background:
            "radial-gradient(ellipse 90% 85% at 50% 50%, transparent 50%, rgba(4, 6, 10, 0.65) 100%)",
          pointerEvents: "none",
        }}
      />
    </AbsoluteFill>
  );
};

const CARD_SURFACE: React.CSSProperties = {
  background: "rgba(13, 17, 26, 0.82)",
  border: "1px solid rgba(255, 255, 255, 0.14)",
  backdropFilter: "blur(20px)",
  boxShadow: "0 24px 64px rgba(0, 0, 0, 0.55)",
};

export interface ValorAnimado {
  desde: number;
  hasta: number;
  prefijo?: string;
  sufijo?: string;
  decimales?: number;
}

export interface ParallaxStatGridProps {
  etiqueta: string;
  valorGrande: string;
  valorAnimado?: ValorAnimado;
  icono?: IconoTech;
  subtitulo?: string;
  pills?: string[];
  acento?: string;
  opacidadFondo?: number;
}

export const ParallaxStatGrid: React.FC<ParallaxStatGridProps> = ({
  etiqueta,
  valorGrande,
  valorAnimado,
  icono,
  subtitulo = "",
  pills = [],
  acento = "#38bdf8",
  opacidadFondo = 0.96,
}) => {
  const { frame, fps, esVertical, progreso, entrada, flotarY, alpha } = useAnimParallax();
  const yEnt = interpolate(entrada, [0, 1], [34, 0]);
  const scaleEnt = interpolate(entrada, [0, 1], [0.94, 1]);
  const fgDriftX = interpolate(progreso, [0, 1], [14, -14]);
  const fgDriftY = interpolate(progreso, [0, 1], [-10, 10]);

  let textoHero = valorGrande;
  if (valorAnimado) {
    const tCount = interpolate(frame, [2, Math.round(fps * 0.85)], [0, 1], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    });
    const eased = 1 - Math.pow(1 - tCount, 3);
    const val = valorAnimado.desde + (valorAnimado.hasta - valorAnimado.desde) * eased;
    const dec = valorAnimado.decimales ?? 0;
    const numStr = dec > 0 ? val.toFixed(dec) : Math.round(val).toString();
    textoHero = `${valorAnimado.prefijo ?? ""}${numStr}${valorAnimado.sufijo ?? ""}`;
  }

  return (
    <AbsoluteFill style={{ backgroundColor: "transparent" }}>
      <FondoCuadriculaParallax
        acento={acento}
        progreso={progreso}
        opacidadFondo={opacidadFondo}
        alpha={alpha}
      />
      <AbsoluteFill
        style={{
          justifyContent: "center",
          alignItems: "center",
          padding: esVertical ? "200px 64px 290px 64px" : "72px 120px",
          opacity: alpha,
        }}
      >
        <div
          style={{
            width: "100%",
            maxWidth: esVertical ? 900 : 1080,
            transform: `translate3d(${fgDriftX}px, ${fgDriftY + yEnt + flotarY}px, 0) scale(${scaleEnt})`,
            ...CARD_SURFACE,
            borderRadius: 24,
            padding: esVertical ? "48px 40px" : "44px 56px",
            textAlign: "center",
          }}
        >
          <div
            style={{
              display: "inline-flex",
              alignItems: "center",
              gap: 10,
              padding: "8px 18px",
              borderRadius: 999,
              border: `1px solid ${acento}55`,
              backgroundColor: `${acento}16`,
              fontFamily: FONT,
              fontSize: esVertical ? 20 : 16,
              fontWeight: 600,
              letterSpacing: 2.2,
              textTransform: "uppercase",
              color: acento,
              marginBottom: 24,
            }}
          >
            {icono ? (
              <TechIcon nombre={icono} size={esVertical ? 22 : 18} color={acento} />
            ) : (
              <span
                style={{
                  width: 8,
                  height: 8,
                  borderRadius: 99,
                  backgroundColor: acento,
                  display: "inline-block",
                }}
              />
            )}
            {etiqueta}
          </div>

          <div
            style={{
              fontFamily: FONT,
              fontSize: esVertical ? 92 : 84,
              fontWeight: 700,
              letterSpacing: -2.2,
              lineHeight: 1.05,
              color: "#f8fafc",
            }}
          >
            {textoHero}
          </div>

          {subtitulo ? (
            <div
              style={{
                fontFamily: FONT,
                fontSize: esVertical ? 32 : 26,
                fontWeight: 400,
                lineHeight: 1.35,
                color: "#cbd5e1",
                marginTop: 20,
              }}
            >
              {subtitulo}
            </div>
          ) : null}

          {pills.length > 0 ? (
            <div
              style={{
                display: "flex",
                flexWrap: "wrap",
                justifyContent: "center",
                gap: 12,
                marginTop: 28,
              }}
            >
              {pills.map((pill, idx) => {
                const p = spring({
                  frame: Math.max(0, frame - 6 - idx * 3),
                  fps,
                  config: { damping: 20, stiffness: 180 },
                });
                return (
                  <span
                    key={idx}
                    style={{
                      opacity: p,
                      transform: `translateY(${interpolate(p, [0, 1], [10, 0])}px)`,
                      fontFamily: FONT,
                      fontSize: esVertical ? 22 : 18,
                      fontWeight: 500,
                      color: "#e2e8f0",
                      backgroundColor: "rgba(255, 255, 255, 0.06)",
                      border: "1px solid rgba(255, 255, 255, 0.12)",
                      borderRadius: 12,
                      padding: "10px 18px",
                    }}
                  >
                    {pill}
                  </span>
                );
              })}
            </div>
          ) : null}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export interface ParallaxSpecItem {
  clave: string;
  valor: string;
  detalle?: string;
  barra?: number;
  acento?: string;
  icono?: IconoTech;
}

export interface ParallaxSpecGridProps {
  titulo: string;
  subtitulo?: string;
  items: ParallaxSpecItem[];
  acento?: string;
  opacidadFondo?: number;
}

export const ParallaxSpecGrid: React.FC<ParallaxSpecGridProps> = ({
  titulo,
  subtitulo = "",
  items,
  acento = "#22c55e",
  opacidadFondo = 0.96,
}) => {
  const { frame, fps, esVertical, progreso, entrada, flotarY, alpha } = useAnimParallax();
  const yEnt = interpolate(entrada, [0, 1], [32, 0]);
  const fgDriftX = interpolate(progreso, [0, 1], [12, -12]);
  const fgDriftY = interpolate(progreso, [0, 1], [-8, 8]);

  return (
    <AbsoluteFill style={{ backgroundColor: "transparent" }}>
      <FondoCuadriculaParallax
        acento={acento}
        progreso={progreso}
        opacidadFondo={opacidadFondo}
        alpha={alpha}
      />
      <AbsoluteFill
        style={{
          justifyContent: "center",
          alignItems: "center",
          padding: esVertical ? "190px 58px 280px 58px" : "64px 120px",
          opacity: alpha,
        }}
      >
        <div
          style={{
            width: "100%",
            maxWidth: esVertical ? 920 : 1040,
            transform: `translate3d(${fgDriftX}px, ${fgDriftY + yEnt + flotarY}px, 0)`,
            ...CARD_SURFACE,
            borderRadius: 24,
            padding: esVertical ? "40px 36px" : "36px 44px",
          }}
        >
          <div
            style={{
              borderBottom: "1px solid rgba(255, 255, 255, 0.1)",
              paddingBottom: 20,
              marginBottom: 18,
            }}
          >
            <div
              style={{
                display: "flex",
                alignItems: "center",
                gap: 12,
                fontFamily: FONT,
                fontSize: esVertical ? 38 : 30,
                fontWeight: 700,
                letterSpacing: -0.6,
                color: "#f8fafc",
              }}
            >
              <span
                style={{
                  width: 5,
                  height: esVertical ? 34 : 28,
                  borderRadius: 3,
                  backgroundColor: acento,
                  display: "inline-block",
                }}
              />
              {titulo}
            </div>
            {subtitulo ? (
              <div
                style={{
                  fontFamily: FONT,
                  fontSize: esVertical ? 23 : 19,
                  fontWeight: 400,
                  color: "#94a3b8",
                  marginTop: 8,
                  paddingLeft: 17,
                }}
              >
                {subtitulo}
              </div>
            ) : null}
          </div>

          <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
            {items.map((item, idx) => {
              const p = spring({
                frame: Math.max(0, frame - 4 - idx * 4),
                fps,
                config: { damping: 22, stiffness: 165 },
              });
              const colorFila = item.acento || acento;
              const pct = typeof item.barra === "number" ? Math.max(0, Math.min(100, item.barra)) : null;

              return (
                <div
                  key={idx}
                  style={{
                    opacity: p,
                    transform: `translateX(${interpolate(p, [0, 1], [-18, 0])}px)`,
                    backgroundColor: "rgba(255, 255, 255, 0.035)",
                    border: "1px solid rgba(255, 255, 255, 0.08)",
                    borderRadius: 16,
                    padding: esVertical ? "20px 24px" : "16px 22px",
                  }}
                >
                  <div
                    style={{
                      display: "flex",
                      justifyContent: "space-between",
                      alignItems: "center",
                      gap: 16,
                    }}
                  >
                    <span
                      style={{
                        display: "inline-flex",
                        alignItems: "center",
                        gap: 10,
                        fontFamily: FONT,
                        fontSize: esVertical ? 26 : 21,
                        fontWeight: 500,
                        color: "#cbd5e1",
                      }}
                    >
                      <TechIcon nombre={item.icono} size={esVertical ? 24 : 20} color={colorFila} />
                      {item.clave}
                    </span>
                    <span
                      style={{
                        fontFamily: FONT,
                        fontSize: esVertical ? 32 : 26,
                        fontWeight: 700,
                        color: "#f8fafc",
                        textAlign: "right",
                      }}
                    >
                      {item.valor}
                    </span>
                  </div>

                  {item.detalle ? (
                    <div
                      style={{
                        fontFamily: FONT,
                        fontSize: esVertical ? 20 : 16,
                        fontWeight: 400,
                        color: "#94a3b8",
                        marginTop: 4,
                      }}
                    >
                      {item.detalle}
                    </div>
                  ) : null}

                  {pct !== null ? (
                    <div
                      style={{
                        marginTop: 12,
                        height: 8,
                        borderRadius: 99,
                        backgroundColor: "rgba(255, 255, 255, 0.08)",
                        overflow: "hidden",
                      }}
                    >
                      <div
                        style={{
                          height: "100%",
                          width: `${pct * p}%`,
                          borderRadius: 99,
                          backgroundColor: colorFila,
                        }}
                      />
                    </div>
                  ) : null}
                </div>
              );
            })}
          </div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export interface ParallaxVersusGridProps {
  titulo: string;
  izqTitulo: string;
  izqDato: string;
  izqDetalle?: string;
  derTitulo: string;
  derDato: string;
  derDetalle?: string;
  veredicto?: string;
  acentoIzq?: string;
  acentoDer?: string;
  opacidadFondo?: number;
}

export const ParallaxVersusGrid: React.FC<ParallaxVersusGridProps> = ({
  titulo,
  izqTitulo,
  izqDato,
  izqDetalle = "",
  derTitulo,
  derDato,
  derDetalle = "",
  veredicto = "",
  acentoIzq = "#94a3b8",
  acentoDer = "#38bdf8",
  opacidadFondo = 0.96,
}) => {
  const { frame, fps, esVertical, progreso, entrada, flotarY, alpha } = useAnimParallax();
  const yEnt = interpolate(entrada, [0, 1], [30, 0]);
  const fgDriftX = interpolate(progreso, [0, 1], [12, -12]);
  const fgDriftY = interpolate(progreso, [0, 1], [-9, 9]);
  const pDer = spring({
    frame: Math.max(0, frame - 6),
    fps,
    config: { damping: 20, stiffness: 170 },
  });

  return (
    <AbsoluteFill style={{ backgroundColor: "transparent" }}>
      <FondoCuadriculaParallax
        acento={acentoDer}
        progreso={progreso}
        opacidadFondo={opacidadFondo}
        alpha={alpha}
      />
      <AbsoluteFill
        style={{
          justifyContent: "center",
          alignItems: "center",
          padding: esVertical ? "190px 58px 280px 58px" : "64px 120px",
          opacity: alpha,
        }}
      >
        <div
          style={{
            width: "100%",
            maxWidth: esVertical ? 920 : 1140,
            transform: `translate3d(${fgDriftX}px, ${fgDriftY + yEnt + flotarY}px, 0)`,
            display: "flex",
            flexDirection: "column",
            gap: 20,
          }}
        >
          <div
            style={{
              textAlign: "center",
              fontFamily: FONT,
              fontSize: esVertical ? 38 : 32,
              fontWeight: 700,
              letterSpacing: -0.6,
              color: "#f8fafc",
              marginBottom: 6,
            }}
          >
            {titulo}
          </div>

          <div
            style={{
              display: "flex",
              flexDirection: esVertical ? "column" : "row",
              alignItems: "stretch",
              gap: 18,
            }}
          >
            <div
              style={{
                flex: 1,
                ...CARD_SURFACE,
                borderRadius: 22,
                borderTop: `3px solid ${acentoIzq}`,
                padding: esVertical ? "34px 32px" : "32px 32px",
              }}
            >
              <div
                style={{
                  fontFamily: FONT,
                  fontSize: esVertical ? 22 : 18,
                  fontWeight: 600,
                  letterSpacing: 1.2,
                  textTransform: "uppercase",
                  color: acentoIzq,
                }}
              >
                {izqTitulo}
              </div>
              <div
                style={{
                  fontFamily: FONT,
                  fontSize: esVertical ? 54 : 46,
                  fontWeight: 700,
                  letterSpacing: -1,
                  color: "#f8fafc",
                  marginTop: 8,
                }}
              >
                {izqDato}
              </div>
              {izqDetalle ? (
                <div
                  style={{
                    fontFamily: FONT,
                    fontSize: esVertical ? 23 : 19,
                    fontWeight: 400,
                    color: "#cbd5e1",
                    marginTop: 8,
                  }}
                >
                  {izqDetalle}
                </div>
              ) : null}
            </div>

            <div
              style={{
                alignSelf: "center",
                padding: "10px 18px",
                borderRadius: 999,
                backgroundColor: "rgba(255, 255, 255, 0.08)",
                border: "1px solid rgba(255, 255, 255, 0.16)",
                fontFamily: FONT,
                fontSize: 18,
                fontWeight: 700,
                letterSpacing: 1.5,
                color: "#f8fafc",
              }}
            >
              VS
            </div>

            <div
              style={{
                flex: 1,
                opacity: pDer,
                transform: `translateY(${interpolate(pDer, [0, 1], [16, 0])}px)`,
                ...CARD_SURFACE,
                borderRadius: 22,
                borderTop: `3px solid ${acentoDer}`,
                padding: esVertical ? "34px 32px" : "32px 32px",
              }}
            >
              <div
                style={{
                  fontFamily: FONT,
                  fontSize: esVertical ? 22 : 18,
                  fontWeight: 600,
                  letterSpacing: 1.2,
                  textTransform: "uppercase",
                  color: acentoDer,
                }}
              >
                {derTitulo}
              </div>
              <div
                style={{
                  fontFamily: FONT,
                  fontSize: esVertical ? 54 : 46,
                  fontWeight: 700,
                  letterSpacing: -1,
                  color: "#f8fafc",
                  marginTop: 8,
                }}
              >
                {derDato}
              </div>
              {derDetalle ? (
                <div
                  style={{
                    fontFamily: FONT,
                    fontSize: esVertical ? 23 : 19,
                    fontWeight: 400,
                    color: "#cbd5e1",
                    marginTop: 8,
                  }}
                >
                  {derDetalle}
                </div>
              ) : null}
            </div>
          </div>

          {veredicto ? (
            <div
              style={{
                alignSelf: "center",
                ...CARD_SURFACE,
                borderRadius: 14,
                padding: "14px 26px",
                fontFamily: FONT,
                fontSize: esVertical ? 22 : 18,
                fontWeight: 500,
                color: "#e2e8f0",
                textAlign: "center",
              }}
            >
              {veredicto}
            </div>
          ) : null}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export interface BarraItem {
  etiqueta: string;
  valor: number;
  textoValor?: string;
  acento?: string;
  icono?: IconoTech;
}

export interface ParallaxChartGridProps {
  titulo: string;
  subtitulo?: string;
  barras: BarraItem[];
  maxValor?: number;
  nota?: string;
  acento?: string;
  opacidadFondo?: number;
}

export const ParallaxChartGrid: React.FC<ParallaxChartGridProps> = ({
  titulo,
  subtitulo = "",
  barras = [],
  maxValor,
  nota = "",
  acento = "#38bdf8",
  opacidadFondo = 0.96,
}) => {
  const { frame, fps, esVertical, progreso, entrada, flotarY, alpha } = useAnimParallax();
  const yEnt = interpolate(entrada, [0, 1], [30, 0]);
  const fgDriftX = interpolate(progreso, [0, 1], [12, -12]);
  const fgDriftY = interpolate(progreso, [0, 1], [-8, 8]);
  const tope = maxValor ?? Math.max(1, ...barras.map((b) => b.valor));

  return (
    <AbsoluteFill style={{ backgroundColor: "transparent" }}>
      <FondoCuadriculaParallax
        acento={acento}
        progreso={progreso}
        opacidadFondo={opacidadFondo}
        alpha={alpha}
      />
      <AbsoluteFill
        style={{
          justifyContent: "center",
          alignItems: "center",
          padding: esVertical ? "190px 58px 280px 58px" : "64px 120px",
          opacity: alpha,
        }}
      >
        <div
          style={{
            width: "100%",
            maxWidth: esVertical ? 920 : 1060,
            transform: `translate3d(${fgDriftX}px, ${fgDriftY + yEnt + flotarY}px, 0)`,
            ...CARD_SURFACE,
            borderRadius: 24,
            padding: esVertical ? "38px 34px" : "34px 42px",
          }}
        >
          <div style={{ marginBottom: 24 }}>
            <div
              style={{
                display: "flex",
                alignItems: "center",
                gap: 12,
                fontFamily: FONT,
                fontSize: esVertical ? 36 : 30,
                fontWeight: 700,
                letterSpacing: -0.6,
                color: "#f8fafc",
              }}
            >
              <TechIcon nombre="trend" size={esVertical ? 30 : 26} color={acento} />
              {titulo}
            </div>
            {subtitulo ? (
              <div
                style={{
                  fontFamily: FONT,
                  fontSize: esVertical ? 22 : 18,
                  color: "#94a3b8",
                  marginTop: 6,
                }}
              >
                {subtitulo}
              </div>
            ) : null}
          </div>

          <div style={{ display: "flex", flexDirection: "column", gap: 18 }}>
            {barras.map((b, idx) => {
              const p = spring({
                frame: Math.max(0, frame - 5 - idx * 5),
                fps,
                config: { damping: 20, stiffness: 145 },
              });
              const pct = Math.max(4, Math.min(100, (b.valor / tope) * 100));
              const col = b.acento || acento;

              return (
                <div key={idx} style={{ opacity: p }}>
                  <div
                    style={{
                      display: "flex",
                      justifyContent: "space-between",
                      alignItems: "center",
                      marginBottom: 8,
                    }}
                  >
                    <span
                      style={{
                        display: "inline-flex",
                        alignItems: "center",
                        gap: 8,
                        fontFamily: FONT,
                        fontSize: esVertical ? 24 : 20,
                        fontWeight: 600,
                        color: "#e2e8f0",
                      }}
                    >
                      <TechIcon nombre={b.icono} size={20} color={col} />
                      {b.etiqueta}
                    </span>
                    <span
                      style={{
                        fontFamily: FONT,
                        fontSize: esVertical ? 28 : 24,
                        fontWeight: 700,
                        color: col,
                      }}
                    >
                      {b.textoValor ?? `${b.valor}`}
                    </span>
                  </div>
                  <div
                    style={{
                      height: esVertical ? 18 : 14,
                      borderRadius: 99,
                      backgroundColor: "rgba(255, 255, 255, 0.08)",
                      overflow: "hidden",
                    }}
                  >
                    <div
                      style={{
                        height: "100%",
                        width: `${pct * p}%`,
                        borderRadius: 99,
                        background: `linear-gradient(90deg, ${col}cc 0%, ${col} 100%)`,
                      }}
                    />
                  </div>
                </div>
              );
            })}
          </div>

          {nota ? (
            <div
              style={{
                marginTop: 22,
                paddingTop: 14,
                borderTop: "1px solid rgba(255, 255, 255, 0.08)",
                fontFamily: FONT,
                fontSize: esVertical ? 20 : 16,
                color: "#94a3b8",
                textAlign: "center",
              }}
            >
              {nota}
            </div>
          ) : null}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export interface CalloutPointerProps {
  texto: string;
  subtexto?: string;
  icono?: IconoTech;
  acento?: string;
  /** Coordenadas normalizadas (0..1) del punto objetivo en pantalla */
  objetivoX?: number;
  objetivoY?: number;
  /** Lado hacia donde se extiende la etiqueta */
  lado?: "izq" | "der" | "arriba" | "abajo";
}

export const CalloutPointer: React.FC<CalloutPointerProps> = ({
  texto,
  subtexto = "",
  icono = "zap",
  acento = "#38bdf8",
  objetivoX = 0.5,
  objetivoY = 0.48,
  lado = "arriba",
}) => {
  const { frame, fps, esVertical, alpha } = useAnimParallax(8);
  const { width, height } = useVideoConfig();

  const x0 = Math.round(objetivoX * width);
  const y0 = Math.round(objetivoY * height);
  const dx = lado === "izq" ? -160 : lado === "der" ? 160 : 70;
  const dy = lado === "arriba" ? -170 : lado === "abajo" ? 170 : -95;
  const x1 = Math.max(80, Math.min(width - 80, x0 + dx));
  const y1 = Math.max(210, Math.min(height - 320, y0 + dy));
  const x2 = lado === "izq" ? x1 - 45 : x1 + 45;

  const d = `M ${x0} ${y0} L ${x1} ${y1} L ${x2} ${y1}`;
  const tLinea = interpolate(frame, [2, Math.round(fps * 0.45)], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const pathProps = evolvePath(tLinea, d);

  const pBox = spring({
    frame: Math.max(0, frame - 6),
    fps,
    config: { damping: 20, stiffness: 185 },
  });
  const pulso = 1 + Math.sin((frame / fps) * Math.PI * 3) * 0.14;

  return (
    <AbsoluteFill style={{ backgroundColor: "transparent", opacity: alpha, pointerEvents: "none" }}>
      <svg width={width} height={height} style={{ position: "absolute", inset: 0 }}>
        <circle cx={x0} cy={y0} r={14 * pulso} fill={`${acento}33`} />
        <circle cx={x0} cy={y0} r={6} fill={acento} />
        <path
          d={d}
          fill="none"
          stroke={acento}
          strokeWidth={3.5}
          strokeLinecap="round"
          strokeLinejoin="round"
          strokeDasharray={pathProps.strokeDasharray}
          strokeDashoffset={pathProps.strokeDashoffset}
        />
      </svg>

      <div
        style={{
          position: "absolute",
          left: lado === "izq" ? undefined : Math.min(width - 440, x2 + 10),
          right: lado === "izq" ? Math.min(width - 440, width - x2 + 10) : undefined,
          top: y1,
          transform: `translateY(-50%) scale(${interpolate(pBox, [0, 1], [0.9, 1])})`,
          opacity: pBox,
          ...CARD_SURFACE,
          border: `1px solid ${acento}66`,
          borderRadius: 14,
          padding: esVertical ? "14px 20px" : "12px 18px",
          display: "inline-flex",
          alignItems: "center",
          gap: 12,
          maxWidth: 420,
        }}
      >
        <TechIcon nombre={icono} size={esVertical ? 26 : 22} color={acento} />
        <div>
          <div
            style={{
              fontFamily: FONT,
              fontSize: esVertical ? 26 : 22,
              fontWeight: 700,
              color: "#f8fafc",
              lineHeight: 1.15,
            }}
          >
            {texto}
          </div>
          {subtexto ? (
            <div
              style={{
                fontFamily: FONT,
                fontSize: esVertical ? 18 : 15,
                color: "#94a3b8",
                marginTop: 3,
              }}
            >
              {subtexto}
            </div>
          ) : null}
        </div>
      </div>
    </AbsoluteFill>
  );
};
