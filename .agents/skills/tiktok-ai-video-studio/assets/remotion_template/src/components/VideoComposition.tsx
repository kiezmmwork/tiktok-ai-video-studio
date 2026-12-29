import React from "react";
import {
  AbsoluteFill,
  Audio,
  Sequence,
  interpolate,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import {
  BackgroundLayer,
  CalloutPill,
  DisclaimerBar,
  EndCardOverlay,
  HeaderLayer,
  PhoneFrame,
  SubtitleOverlay,
} from "./Overlays";
import {
  TvChartPanScene,
  TvIndicatorSearchScene,
  TvIndicatorSettingsScene,
  TvSearchResultsScene,
} from "./TradingViewScenes";
import {
  ConceptCardsScene,
  ScreenshotSpotlightScene,
} from "./GenericScenes";
import type { SceneConfig, VideoProject } from "../schema/videoSchema";

const SFX_FILES: Record<string, string> = {
  whoosh: "audio/sfx/whoosh.wav",
  pop: "audio/sfx/pop.wav",
  confetti: "audio/sfx/confetti.wav",
  typing: "audio/sfx/typing.wav",
  alert: "audio/sfx/alert.wav",
  impact: "audio/sfx/impact.wav",
  click: "audio/sfx/click.wav",
};

const SceneVisualRouter: React.FC<{ scene: SceneConfig }> = ({ scene }) => {
  const { visual } = scene;
  switch (visual.kind) {
    case "tv_chart_pan":
      return <TvChartPanScene visual={visual} />;
    case "tv_indicator_search":
      return <TvIndicatorSearchScene visual={visual} />;
    case "tv_search_results":
      return <TvSearchResultsScene visual={visual} />;
    case "tv_indicator_settings":
      return <TvIndicatorSettingsScene visual={visual} />;
    case "screenshot_spotlight":
      return <ScreenshotSpotlightScene visual={visual} />;
    case "concept_cards":
      return <ConceptCardsScene visual={visual} />;
  }
};

const SingleSceneView: React.FC<{ scene: SceneConfig }> = ({ scene }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  // Snappy horizontal whip-pan with motion blur on entry
  let tx = 0;
  let blurPx = 0;
  let opacity = 1;

  if (scene.transitionIn === "whip_left") {
    const dur = 7;
    if (frame < dur) {
      tx = interpolate(frame, [0, dur], [180, 0], {
        extrapolateRight: "clamp",
      });
      blurPx = interpolate(frame, [0, 3, dur], [14, 7, 0], {
        extrapolateRight: "clamp",
      });
      opacity = interpolate(frame, [0, 3], [0.45, 1], {
        extrapolateRight: "clamp",
      });
    }
  } else if (scene.transitionIn === "fade") {
    opacity = interpolate(frame, [0, 6], [0, 1], { extrapolateRight: "clamp" });
  }

  // Optional impact shake on phone frame
  let shakeOffset = { x: 0, y: 0 };
  if (
    scene.visual.kind === "tv_chart_pan" &&
    scene.visual.impactAtSec !== undefined
  ) {
    const impF = Math.round(scene.visual.impactAtSec * fps);
    const dt = frame - impF;
    if (dt >= 0 && dt <= 10) {
      const decay = 1 - dt / 10;
      shakeOffset = {
        x: Math.sin(dt * 3.4) * 18 * decay,
        y: Math.cos(dt * 4.1) * 12 * decay,
      };
    }
  }

  return (
    <AbsoluteFill>
      <BackgroundLayer mood={scene.mood} />

      <AbsoluteFill
        style={{
          transform: `translateX(${tx}px)`,
          filter: blurPx > 0.2 ? `blur(${blurPx}px)` : "none",
          opacity,
        }}
      >
        <HeaderLayer
          stepBadge={scene.stepBadge}
          stepBadgeVariant={scene.stepBadgeVariant}
          titleLines={scene.titleLines}
          hookTitleStyle={scene.hookTitleStyle}
        />

        <PhoneFrame shakeOffset={shakeOffset}>
          <SceneVisualRouter scene={scene} />
        </PhoneFrame>

        {scene.callout && <CalloutPill callout={scene.callout} />}
        {scene.endCard && <EndCardOverlay endCard={scene.endCard} />}
        <DisclaimerBar text={scene.disclaimer} />
      </AbsoluteFill>

      <SubtitleOverlay subtitles={scene.subtitles} />

      {/* Per-scene TTS voice */}
      {scene.audioFile && (
        <Audio src={staticFile(scene.audioFile)} volume={1.0} />
      )}

      {/* Per-scene SFX cues */}
      {scene.sfx.map((cue, idx) => {
        const startFrame = Math.max(0, Math.round(cue.atSec * fps));
        const sfxPath = SFX_FILES[cue.type];
        if (!sfxPath) return null;
        return (
          <Sequence key={idx} from={startFrame} durationInFrames={fps * 2}>
            <Audio src={staticFile(sfxPath)} volume={cue.volume} />
          </Sequence>
        );
      })}
    </AbsoluteFill>
  );
};

export const TikTokVideoComposition: React.FC<{ project: VideoProject }> = ({
  project,
}) => {
  const { fps, durationInFrames } = useVideoConfig();

  let frameCursor = 0;
  const scheduledScenes = project.scenes.map((scene) => {
    const durMs = scene.durationMs ?? 3500;
    const durFrames = Math.max(15, Math.round((durMs / 1000) * fps));
    const start = frameCursor;
    frameCursor += durFrames;
    return { scene, start, durFrames };
  });

  return (
    <AbsoluteFill style={{ backgroundColor: "#060A14" }}>
      {/* Continuous BGM with gentle fade-out */}
      {project.bgm?.file && (
        <Audio
          src={staticFile(project.bgm.file)}
          loop
          volume={(f) => {
            const fadeOut = interpolate(
              f,
              [Math.max(0, durationInFrames - fps), durationInFrames],
              [1, 0.05],
              { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
            );
            return (project.bgm?.volume ?? 0.14) * fadeOut;
          }}
        />
      )}

      {scheduledScenes.map(({ scene, start, durFrames }) => (
        <Sequence
          key={scene.id}
          from={start}
          durationInFrames={durFrames}
          name={scene.id}
        >
          <SingleSceneView scene={scene} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
