import React from "react";
import { Composition } from "remotion";
import {
  CalloutBadge,
  ChapterTitle,
  LowerThird,
  MinimalCallout,
  MinimalTitleCard,
  SpecCard,
  VersusCard,
} from "./Plantillas";
import {
  CalloutPointer,
  ParallaxChartGrid,
  ParallaxSpecGrid,
  ParallaxStatGrid,
  ParallaxVersusGrid,
} from "./ParallaxTech";
import { TikTokSubtitles } from "./TikTokSubtitles";

interface BaseProps {
  duracionSeg?: number;
  fps?: number;
  ancho?: number;
  alto?: number;
}

const calcMeta = ({ props }: { props: Record<string, unknown> }) => {
  const p = props as BaseProps;
  const fps = typeof p.fps === "number" && p.fps > 0 ? Math.round(p.fps) : 30;
  const dur = typeof p.duracionSeg === "number" && p.duracionSeg > 0 ? p.duracionSeg : 4;
  return {
    durationInFrames: Math.max(15, Math.round(dur * fps)),
    fps,
    width: typeof p.ancho === "number" && p.ancho > 0 ? p.ancho : 1920,
    height: typeof p.alto === "number" && p.alto > 0 ? p.alto : 1080,
  };
};

export const Root: React.FC = () => {
  return (
    <>
      <Composition
        id="LowerThird"
        component={LowerThird as unknown as React.FC<Record<string, unknown>>}
        durationInFrames={120}
        fps={30}
        width={1920}
        height={1080}
        defaultProps={{ titulo: "Título de ejemplo", subtitulo: "Subtítulo", acento: "#38bdf8", duracionSeg: 4 }}
        calculateMetadata={calcMeta}
      />
      <Composition
        id="CalloutBadge"
        component={CalloutBadge as unknown as React.FC<Record<string, unknown>>}
        durationInFrames={105}
        fps={30}
        width={1920}
        height={1080}
        defaultProps={{ texto: "120 FPS", etiqueta: "Rendimiento", acento: "#facc15", posicion: "arriba-der", duracionSeg: 3.5 }}
        calculateMetadata={calcMeta}
      />
      <Composition
        id="SpecCard"
        component={SpecCard as unknown as React.FC<Record<string, unknown>>}
        durationInFrames={150}
        fps={30}
        width={1920}
        height={1080}
        defaultProps={{
          titulo: "Especificaciones",
          items: [
            { clave: "Pantalla", valor: "OLED 120 Hz" },
            { clave: "Batería", valor: "80 Wh" },
          ],
          acento: "#22c55e",
          duracionSeg: 5,
        }}
        calculateMetadata={calcMeta}
      />
      <Composition
        id="VersusCard"
        component={VersusCard as unknown as React.FC<Record<string, unknown>>}
        durationInFrames={135}
        fps={30}
        width={1920}
        height={1080}
        defaultProps={{
          izqTitulo: "Consola A",
          izqDato: "60 FPS",
          derTitulo: "Consola B",
          derDato: "120 FPS",
          duracionSeg: 4.5,
        }}
        calculateMetadata={calcMeta}
      />
      <Composition
        id="ChapterTitle"
        component={ChapterTitle as unknown as React.FC<Record<string, unknown>>}
        durationInFrames={90}
        fps={30}
        width={1920}
        height={1080}
        defaultProps={{ numero: "PARTE 1", titulo: "Pruebas reales", acento: "#facc15", duracionSeg: 3 }}
        calculateMetadata={calcMeta}
      />
      <Composition
        id="ParallaxStatGrid"
        component={ParallaxStatGrid as unknown as React.FC<Record<string, unknown>>}
        durationInFrames={180}
        fps={60}
        width={1080}
        height={1920}
        defaultProps={{
          etiqueta: "FRAME GENERATION",
          valorGrande: "40 → 80 FPS",
          subtitulo: "Duplica fotogramas en juegos exigentes",
          pills: ["1080p", "17W TDP", "Latencia baja"],
          acento: "#38bdf8",
          duracionSeg: 3,
        }}
        calculateMetadata={calcMeta}
      />
      <Composition
        id="ParallaxSpecGrid"
        component={ParallaxSpecGrid as unknown as React.FC<Record<string, unknown>>}
        durationInFrames={210}
        fps={60}
        width={1080}
        height={1920}
        defaultProps={{
          titulo: "Z2 Extreme + 24 GB RAM",
          subtitulo: "Configuración recomendada",
          items: [
            { clave: "VRAM recomendada", valor: "8 GB", barra: 35, acento: "#22c55e" },
            { clave: "Sistema operativo", valor: "16 GB", barra: 65, acento: "#38bdf8" },
          ],
          acento: "#22c55e",
          duracionSeg: 3.5,
        }}
        calculateMetadata={calcMeta}
      />
      <Composition
        id="ParallaxVersusGrid"
        component={ParallaxVersusGrid as unknown as React.FC<Record<string, unknown>>}
        durationInFrames={210}
        fps={60}
        width={1080}
        height={1920}
        defaultProps={{
          titulo: "¿OLED vale +$5,000?",
          izqTitulo: "Xbox Ally X",
          izqDato: "$20,000",
          izqDetalle: "IPS 7\" · 120 Hz · VRR",
          derTitulo: "20 Aniversario",
          derDato: "$25,000",
          derDetalle: "OLED · Mejor ventilación",
          veredicto: "Misma potencia · Solo cambia pantalla y botones",
          acentoIzq: "#94a3b8",
          acentoDer: "#22c55e",
          duracionSeg: 3.5,
        }}
        calculateMetadata={calcMeta}
      />
      <Composition
        id="ParallaxChartGrid"
        component={ParallaxChartGrid as unknown as React.FC<Record<string, unknown>>}
        durationInFrames={210}
        fps={60}
        width={1080}
        height={1920}
        defaultProps={{
          titulo: "Horas de batería reales",
          subtitulo: "Comparativa por consumo (TDP)",
          barras: [
            { etiqueta: "Switch 2 (AAA)", valor: 2.5, textoValor: "2.5 h", acento: "#ef4444", icono: "gamepad" },
            { etiqueta: "Ally X (15W)", valor: 3.0, textoValor: "3.0 h", acento: "#38bdf8", icono: "zap" },
            { etiqueta: "Ally X (7–12W)", valor: 7.0, textoValor: "5–7 h", acento: "#22c55e", icono: "battery" },
          ],
          maxValor: 7.5,
          nota: "Procesador Z2 Extreme + batería 80 Wh",
          acento: "#22c55e",
          duracionSeg: 3.5,
        }}
        calculateMetadata={calcMeta}
      />
      <Composition
        id="CalloutPointer"
        component={CalloutPointer as unknown as React.FC<Record<string, unknown>>}
        durationInFrames={180}
        fps={60}
        width={1080}
        height={1920}
        defaultProps={{
          texto: "Z2 Extreme + 80 Wh",
          subtexto: "Mayor eficiencia por watt",
          icono: "cpu",
          acento: "#38bdf8",
          objetivoX: 0.5,
          objetivoY: 0.5,
          lado: "arriba",
          duracionSeg: 3,
        }}
        calculateMetadata={calcMeta}
      />
      <Composition
        id="TikTokSubtitles"
        component={TikTokSubtitles as unknown as React.FC<Record<string, unknown>>}
        durationInFrames={300}
        fps={60}
        width={1080}
        height={1920}
        defaultProps={{
          palabras: [
            { palabra: "Este", inicio: 0.0, fin: 0.3 },
            { palabra: "truco", inicio: 0.3, fin: 0.7 },
            { palabra: "duplica", inicio: 0.7, fin: 1.2 },
            { palabra: "tus", inicio: 1.2, fin: 1.5 },
            { palabra: "FPS", inicio: 1.5, fin: 2.1 },
          ],
          acento: "#facc15",
          duracionSeg: 5,
        }}
        calculateMetadata={calcMeta}
      />
      <Composition
        id="MinimalTitleCard"
        component={MinimalTitleCard as unknown as React.FC<Record<string, unknown>>}
        durationInFrames={90}
        fps={30}
        width={1920}
        height={1080}
        defaultProps={{
          titulo: "tres pasos clave",
          subtitulo: "",
          fondo: "#f4f5f7",
          colorTexto: "#111827",
          transparente: false,
          duracionSeg: 2.2,
        }}
        calculateMetadata={calcMeta}
      />
      <Composition
        id="MinimalCallout"
        component={MinimalCallout as unknown as React.FC<Record<string, unknown>>}
        durationInFrames={90}
        fps={30}
        width={1920}
        height={1080}
        defaultProps={{
          texto: "paso 1",
          subtexto: "encuentra tu idea",
          posicion: "arriba-izq",
          acento: "#fde047",
          duracionSeg: 2.5,
        }}
        calculateMetadata={calcMeta}
      />
    </>
  );
};
