import React from "react";
import {
  Img,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { FONT_FAMILY } from "./FontSetup";
import { COLORS } from "./Overlays";
import type { SceneVisual } from "../schema/videoSchema";

type ScreenshotVisual = Extract<SceneVisual, { kind: "screenshot_spotlight" }>;
type ConceptCardsVisual = Extract<SceneVisual, { kind: "concept_cards" }>;

/**
 * Reusable generic scene for ANY mobile app or website screenshot
 * with smooth zoom + dimmed spotlight + colored highlight frame.
 */
export const ScreenshotSpotlightScene: React.FC<{
  visual: ScreenshotVisual;
}> = ({ visual }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const startZoomFrame = Math.round(visual.startZoomSec * fps);
  const zoomProgress = spring({
    frame: Math.max(0, frame - startZoomFrame),
    fps,
    config: { damping: 18, stiffness: 120, mass: 0.9 },
  });

  const scale = interpolate(zoomProgress, [0, 1], [1, visual.zoomScale]);
  const originX = visual.focusBox
    ? `${visual.focusBox.xPct + visual.focusBox.wPct / 2}%`
    : "50%";
  const originY = visual.focusBox
    ? `${visual.focusBox.yPct + visual.focusBox.hPct / 2}%`
    : "50%";

  const boxColor =
    visual.focusBox?.color === "red"
      ? COLORS.red
      : visual.focusBox?.color === "green"
      ? COLORS.green
      : visual.focusBox?.color === "blue"
      ? COLORS.blue
      : COLORS.gold;

  return (
    <div
      style={{
        position: "relative",
        width: "100%",
        height: "100%",
        backgroundColor: "#0F172A",
        overflow: "hidden",
      }}
    >
      <div
        style={{
          width: "100%",
          height: "100%",
          transform: `scale(${scale})`,
          transformOrigin: `${originX} ${originY}`,
          position: "relative",
        }}
      >
        <Img
          src={staticFile(visual.imageSrc)}
          style={{
            width: "100%",
            height: "100%",
            objectFit: "cover",
          }}
        />
        {visual.focusBox && (
          <div
            style={{
              position: "absolute",
              left: `${visual.focusBox.xPct}%`,
              top: `${visual.focusBox.yPct}%`,
              width: `${visual.focusBox.wPct}%`,
              height: `${visual.focusBox.hPct}%`,
              border: `6px solid ${boxColor}`,
              borderRadius: 16,
              boxShadow: `0 0 0 9999px rgba(6, 10, 20, ${
                0.55 * zoomProgress
              }), 0 0 32px ${boxColor}99`,
              opacity: zoomProgress,
            }}
          />
        )}
      </div>
    </div>
  );
};

/**
 * Reusable generic scene for educational / tip / checklist / comparison content.
 */
export const ConceptCardsScene: React.FC<{
  visual: ConceptCardsVisual;
}> = ({ visual }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const accentColor = {
    gold: COLORS.gold,
    green: COLORS.green,
    red: COLORS.red,
    blue: COLORS.blue,
  };

  return (
    <div
      style={{
        width: "100%",
        height: "100%",
        background: "linear-gradient(180deg, #0F172A 0%, #1E293B 100%)",
        padding: "56px 40px",
        display: "flex",
        flexDirection: "column",
        gap: 28,
        fontFamily: FONT_FAMILY,
      }}
    >
      {visual.cards.map((card, idx) => {
        const delay = idx * 8;
        const pop = spring({
          frame: Math.max(0, frame - delay),
          fps,
          config: { damping: 14, stiffness: 200, mass: 0.7 },
        });
        const tx = interpolate(pop, [0, 1], [60, 0]);
        const accent = accentColor[card.accent];

        return (
          <div
            key={idx}
            style={{
              backgroundColor: "rgba(255,255,255,0.06)",
              borderRadius: 26,
              padding: "30px 32px",
              borderLeft: `10px solid ${accent}`,
              borderTop: "1px solid rgba(255,255,255,0.1)",
              borderRight: "1px solid rgba(255,255,255,0.1)",
              borderBottom: "1px solid rgba(255,255,255,0.1)",
              display: "flex",
              alignItems: "center",
              gap: 24,
              opacity: pop,
              transform: `translateX(${tx}px)`,
            }}
          >
            <div
              style={{
                width: 72,
                height: 72,
                borderRadius: 20,
                backgroundColor: `${accent}22`,
                color: accent,
                fontSize: 38,
                fontWeight: 900,
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                flexShrink: 0,
              }}
            >
              {card.icon}
            </div>
            <div style={{ display: "flex", flexDirection: "column", gap: 6 }}>
              <div
                style={{
                  color: "#FFFFFF",
                  fontSize: 34,
                  fontWeight: 800,
                  lineHeight: 1.2,
                }}
              >
                {card.title}
              </div>
              {card.subtitle && (
                <div
                  style={{
                    color: "#CBD5E1",
                    fontSize: 25,
                    fontWeight: 500,
                    lineHeight: 1.35,
                  }}
                >
                  {card.subtitle}
                </div>
              )}
            </div>
          </div>
        );
      })}
    </div>
  );
};
