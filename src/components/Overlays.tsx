import React from "react";
import {
  AbsoluteFill,
  interpolate,
  spring,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { FONT_FAMILY } from "./FontSetup";
import type { SceneConfig, SubtitleChunk } from "../schema/videoSchema";

export const COLORS = {
  gold: "#FACC15",
  goldDeep: "#EAB308",
  goldText: "#111827",
  red: "#EF4444",
  green: "#22C55E",
  blue: "#3B82F6",
  orange: "#F97316",
  darkCard: "rgba(12, 18, 32, 0.94)",
};

export const BackgroundLayer: React.FC<{ mood: "navy" | "warning" }> = ({
  mood,
}) => {
  const frame = useCurrentFrame();
  const pulse = Math.sin(frame * 0.08) * 0.06;

  if (mood === "warning") {
    return (
      <AbsoluteFill
        style={{
          background:
            "radial-gradient(circle at 50% 18%, #3B0D16 0%, #140914 48%, #070A12 100%)",
        }}
      >
        <div
          style={{
            position: "absolute",
            inset: 0,
            background: `radial-gradient(circle at 50% 45%, rgba(239, 68, 68, ${
              0.16 + pulse
            }) 0%, transparent 62%)`,
          }}
        />
      </AbsoluteFill>
    );
  }

  return (
    <AbsoluteFill
      style={{
        background:
          "radial-gradient(circle at 50% 12%, #142240 0%, #0B1224 45%, #060A14 100%)",
      }}
    >
      <div
        style={{
          position: "absolute",
          inset: 0,
          background:
            "radial-gradient(circle at 50% 0%, rgba(56, 189, 248, 0.09) 0%, transparent 52%)",
        }}
      />
    </AbsoluteFill>
  );
};

export const HeaderLayer: React.FC<{
  stepBadge?: string;
  stepBadgeVariant?: "gold" | "red" | "green" | "blue";
  titleLines: string[];
  hookTitleStyle?: boolean;
}> = ({
  stepBadge,
  stepBadgeVariant = "gold",
  titleLines,
  hookTitleStyle = false,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const enter = spring({
    frame,
    fps,
    config: { damping: 16, stiffness: 220, mass: 0.7 },
  });
  const translateY = interpolate(enter, [0, 1], [-24, 0]);
  const opacity = interpolate(frame, [0, 6], [0, 1], {
    extrapolateRight: "clamp",
  });

  const badgeBg =
    stepBadgeVariant === "red"
      ? COLORS.red
      : stepBadgeVariant === "green"
      ? COLORS.green
      : stepBadgeVariant === "blue"
      ? COLORS.blue
      : COLORS.gold;
  const badgeColor = stepBadgeVariant === "gold" ? "#0F172A" : "#FFFFFF";

  return (
    <div
      style={{
        position: "absolute",
        top: 128,
        left: 44,
        right: 44,
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        gap: 16,
        opacity,
        transform: `translateY(${translateY}px)`,
        zIndex: 25,
        fontFamily: FONT_FAMILY,
      }}
    >
      {stepBadge && (
        <div
          style={{
            backgroundColor: badgeBg,
            color: badgeColor,
            fontSize: 30,
            fontWeight: 900,
            letterSpacing: "0.06em",
            padding: "9px 30px",
            borderRadius: 999,
            textTransform: "uppercase",
            boxShadow: `0 8px 26px ${badgeBg}55`,
          }}
        >
          {stepBadge}
        </div>
      )}
      <div
        style={{
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          textAlign: "center",
          lineHeight: 1.14,
        }}
      >
        {titleLines.map((line, i) => (
          <div
            key={i}
            style={{
              fontSize: titleLines.length === 1 ? 66 : 64,
              fontWeight: 900,
              letterSpacing: "-0.015em",
              textTransform: "uppercase",
              color:
                hookTitleStyle && i === 0
                  ? COLORS.gold
                  : "#FFFFFF",
              textShadow: "0 6px 24px rgba(0,0,0,0.55)",
            }}
          >
            {line}
          </div>
        ))}
      </div>
    </div>
  );
};

export const PhoneFrame: React.FC<{
  children: React.ReactNode;
  shakeOffset?: { x: number; y: number };
}> = ({ children, shakeOffset = { x: 0, y: 0 } }) => {
  return (
    <div
      style={{
        position: "absolute",
        top: 390,
        left: 96,
        width: 888,
        height: 1360,
        borderRadius: 68,
        backgroundColor: "#0F172A",
        padding: 16,
        boxShadow:
          "0 36px 90px rgba(0, 0, 0, 0.72), 0 0 0 2px rgba(255,255,255,0.14)",
        transform: `translate(${shakeOffset.x}px, ${shakeOffset.y}px)`,
        zIndex: 10,
      }}
    >
      <div
        style={{
          position: "relative",
          width: "100%",
          height: "100%",
          borderRadius: 54,
          backgroundColor: "#FFFFFF",
          overflow: "hidden",
        }}
      >
        {children}
      </div>
    </div>
  );
};

export const ConfettiBurst: React.FC<{
  startFrame: number;
  originY?: number;
}> = ({ startFrame, originY = 470 }) => {
  const frame = useCurrentFrame();
  const elapsed = frame - startFrame;
  if (elapsed < 0 || elapsed > 55) return null;

  const palette = ["#FACC15", "#22C55E", "#38BDF8", "#F97316", "#EC4899", "#A855F7"];
  const pieces = Array.from({ length: 34 }, (_, i) => {
    // Deterministic pseudo-random per particle
    const angle = ((i * 137.5) % 360) * (Math.PI / 180);
    const speed = 10 + ((i * 29) % 18);
    const vx = Math.cos(angle) * speed * 1.15;
    const vy = Math.sin(angle) * speed * 0.9 - 10;
    const t = elapsed / 1.0;
    const x = 540 + vx * t;
    const y = originY + vy * t + 0.42 * t * t;
    const rot = (i * 41 + elapsed * (i % 2 === 0 ? 14 : -12)) % 360;
    const opacity = interpolate(elapsed, [30, 52], [1, 0], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    });
    const w = 16 + (i % 3) * 8;
    const h = 10 + (i % 2) * 8;
    return { x, y, rot, opacity, w, h, color: palette[i % palette.length] };
  });

  return (
    <AbsoluteFill style={{ pointerEvents: "none", zIndex: 45 }}>
      {pieces.map((p, idx) => (
        <div
          key={idx}
          style={{
            position: "absolute",
            left: p.x,
            top: p.y,
            width: p.w,
            height: p.h,
            backgroundColor: p.color,
            borderRadius: 3,
            opacity: p.opacity,
            transform: `rotate(${p.rot}deg)`,
          }}
        />
      ))}
    </AbsoluteFill>
  );
};

export const CalloutPill: React.FC<{
  callout: NonNullable<SceneConfig["callout"]>;
}> = ({ callout }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const startFrame = Math.round(callout.delaySec * fps);
  const localFrame = frame - startFrame;
  if (localFrame < 0) return null;

  const endLocalFrame =
    callout.durationSec !== undefined
      ? Math.round(callout.durationSec * fps)
      : undefined;
  if (endLocalFrame !== undefined && localFrame > endLocalFrame + 8) {
    return null;
  }

  const pop = spring({
    frame: localFrame,
    fps,
    config: { damping: 11, stiffness: 260, mass: 0.65 },
  });
  const exitOpacity =
    endLocalFrame !== undefined
      ? interpolate(localFrame, [endLocalFrame, endLocalFrame + 7], [1, 0], {
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
        })
      : 1;

  const bgMap = {
    gold: COLORS.gold,
    red: COLORS.red,
    green: "#16A34A",
    blue: COLORS.blue,
    dark: "rgba(15, 23, 42, 0.94)",
  };
  const fgMap = {
    gold: "#0F172A",
    red: "#FFFFFF",
    green: "#FFFFFF",
    blue: "#FFFFFF",
    dark: "#FFFFFF",
  };

  const topPos =
    callout.position === "top"
      ? 422
      : callout.position === "middle"
      ? 1120
      : 1215;

  return (
    <>
      {callout.confetti && (
        <ConfettiBurst startFrame={startFrame} originY={topPos + 30} />
      )}
      <div
        style={{
          position: "absolute",
          top: topPos,
          left: 0,
          right: 0,
          display: "flex",
          justifyContent: "center",
          zIndex: 40,
          pointerEvents: "none",
        }}
      >
        <div
          style={{
            backgroundColor: bgMap[callout.variant],
            color: fgMap[callout.variant],
            fontFamily: FONT_FAMILY,
            fontSize: 40,
            fontWeight: 900,
            padding: "18px 42px",
            borderRadius: 24,
            boxShadow: "0 18px 40px rgba(0,0,0,0.45)",
            transform: `scale(${pop * interpolate(exitOpacity, [0, 1], [0.9, 1])})`,
            opacity: exitOpacity,
            border:
              callout.variant === "gold"
                ? "2px solid rgba(255,255,255,0.45)"
                : "2px solid rgba(255,255,255,0.22)",
          }}
        >
          {callout.text}
        </div>
      </div>
    </>
  );
};

export const EndCardOverlay: React.FC<{
  endCard: NonNullable<SceneConfig["endCard"]>;
}> = ({ endCard }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const startFrame = Math.round(endCard.appearAtSec * fps);
  const localFrame = frame - startFrame;
  if (localFrame < 0) return null;

  const pop = spring({
    frame: localFrame,
    fps,
    config: { damping: 12, stiffness: 220, mass: 0.7 },
  });
  const ctaPop = spring({
    frame: Math.max(0, localFrame - 5),
    fps,
    config: { damping: 11, stiffness: 250, mass: 0.65 },
  });

  return (
    <>
      {endCard.confetti && (
        <ConfettiBurst startFrame={startFrame + 2} originY={1220} />
      )}
      <div
        style={{
          position: "absolute",
          top: 990,
          left: 132,
          right: 132,
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          gap: 24,
          zIndex: 42,
          fontFamily: FONT_FAMILY,
        }}
      >
        <div
          style={{
            width: "100%",
            backgroundColor: "rgba(12, 18, 32, 0.96)",
            borderRadius: 30,
            padding: "30px 36px",
            textAlign: "center",
            border: "2px solid rgba(250, 204, 21, 0.35)",
            boxShadow: "0 24px 60px rgba(0, 0, 0, 0.65)",
            transform: `scale(${pop})`,
          }}
        >
          <div
            style={{
              color: COLORS.gold,
              fontSize: 30,
              fontWeight: 800,
              letterSpacing: "0.08em",
              marginBottom: 8,
            }}
          >
            {endCard.eyebrow}
          </div>
          <div
            style={{
              color: "#FFFFFF",
              fontSize: 44,
              fontWeight: 900,
              lineHeight: 1.2,
              textTransform: "uppercase",
            }}
          >
            {endCard.title}
          </div>
        </div>

        <div
          style={{
            width: "100%",
            backgroundColor: COLORS.gold,
            color: "#0F172A",
            borderRadius: 24,
            padding: "24px 32px",
            textAlign: "center",
            fontSize: 40,
            fontWeight: 900,
            boxShadow: "0 16px 40px rgba(250, 204, 21, 0.38)",
            transform: `scale(${ctaPop})`,
          }}
        >
          {endCard.ctaText}
        </div>
      </div>
    </>
  );
};

export const DisclaimerBar: React.FC<{ text?: string }> = ({ text }) => {
  if (!text) return null;
  return (
    <div
      style={{
        position: "absolute",
        bottom: 340,
        left: 112,
        right: 112,
        textAlign: "center",
        fontFamily: FONT_FAMILY,
        fontSize: 25,
        fontWeight: 600,
        color: "rgba(255,255,255,0.82)",
        backgroundColor: "rgba(10, 15, 28, 0.72)",
        padding: "10px 22px",
        borderRadius: 12,
        zIndex: 32,
      }}
    >
      {text}
    </div>
  );
};

function renderHighlightedText(text: string, highlightWords: string[]) {
  if (!highlightWords || highlightWords.length === 0) {
    return <span>{text}</span>;
  }

  // Sort longer phrases first so multi-word Vietnamese terms match cleanly
  const sorted = [...highlightWords]
    .filter(Boolean)
    .sort((a, b) => b.length - a.length);
  const escaped = sorted.map((w) => w.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"));
  const regex = new RegExp(`(${escaped.join("|")})`, "gi");
  const parts = text.split(regex);

  return parts.map((part, idx) => {
    const isHit = sorted.some(
      (kw) => kw.toLowerCase() === part.toLowerCase()
    );
    return (
      <span
        key={idx}
        style={{
          color: isHit ? COLORS.gold : "#FFFFFF",
        }}
      >
        {part}
      </span>
    );
  });
}

export const SubtitleOverlay: React.FC<{
  subtitles: SubtitleChunk[];
}> = ({ subtitles }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const currentMs = (frame / fps) * 1000;

  const active = subtitles.find(
    (s) => currentMs >= s.startMs && currentMs < s.endMs
  );
  if (!active) return null;

  const chunkAgeFrames = Math.max(0, frame - (active.startMs / 1000) * fps);
  const pop = spring({
    frame: chunkAgeFrames,
    fps,
    config: { damping: 18, stiffness: 360, mass: 0.45 },
  });
  const scale = interpolate(pop, [0, 1], [0.92, 1]);

  return (
    <div
      style={{
        position: "absolute",
        bottom: 430,
        left: 64,
        right: 64,
        display: "flex",
        justifyContent: "center",
        zIndex: 50,
        pointerEvents: "none",
      }}
    >
      <div
        style={{
          backgroundColor: "rgba(13, 19, 34, 0.92)",
          padding: "20px 36px",
          borderRadius: 22,
          fontFamily: FONT_FAMILY,
          fontSize: 48,
          fontWeight: 800,
          lineHeight: 1.25,
          textAlign: "center",
          maxWidth: 920,
          boxShadow:
            "0 14px 36px rgba(0,0,0,0.52), 0 0 0 1.5px rgba(255,255,255,0.10)",
          transform: `scale(${scale})`,
        }}
      >
        {renderHighlightedText(active.text, active.highlightWords)}
      </div>
    </div>
  );
};
