import { z } from "zod";

export const WordTimingSchema = z.object({
  word: z.string(),
  startMs: z.number(),
  endMs: z.number(),
});

export const SubtitleChunkSchema = z.object({
  text: z.string(),
  startMs: z.number(),
  endMs: z.number(),
  highlightWords: z.array(z.string()).default([]),
});

export const CalloutBadgeSchema = z.object({
  text: z.string(),
  variant: z.enum(["gold", "red", "green", "blue", "dark"]).default("gold"),
  position: z.enum(["top", "middle", "lower"]).default("middle"),
  delaySec: z.number().default(0.35),
  durationSec: z.number().optional(),
  confetti: z.boolean().default(false),
});

export const SfxCueSchema = z.object({
  type: z.enum([
    "whoosh",
    "pop",
    "confetti",
    "typing",
    "alert",
    "impact",
    "click",
  ]),
  atSec: z.number().default(0),
  volume: z.number().default(0.75),
});

// --- Modular Scene Visual Payloads ---

export const TvChartPanVisualSchema = z.object({
  kind: z.literal("tv_chart_pan"),
  symbol: z.string().default("XAUUSD"),
  symbolTitle: z.string().default("Gold Spot / U.S. Dollar"),
  timeframe: z.string().default("5m"),
  basePrice: z.number().default(3605),
  priceStep: z.number().default(10),
  seed: z.number().default(42),
  showSignals: z.boolean().default(true),
  noisySignals: z.boolean().default(false),
  showLeftToolbar: z.boolean().default(false),
  showPriceHeader: z.boolean().default(false),
  panSpeed: z.number().default(1),
  /** Optional smooth zoom into a toolbar button or chart region */
  zoomTarget: z
    .object({
      area: z.enum(["indicators_btn", "save_layout", "indicator_row", "none"]),
      startAtSec: z.number().default(2.5),
      scale: z.number().default(1.75),
      highlightLabel: z.string().optional(),
      highlightColor: z.enum(["gold", "orange", "green", "red"]).default("gold"),
    })
    .optional(),
  /** Dramatic impact flash + shake (e.g., for warning moments) */
  impactAtSec: z.number().optional(),
});

export const TvIndicatorSearchVisualSchema = z.object({
  kind: z.literal("tv_indicator_search"),
  query: z.string(),
  typingStartSec: z.number().default(0.25),
  typingDurationSec: z.number().default(1.1),
});

export const TvSearchResultsVisualSchema = z.object({
  kind: z.literal("tv_search_results"),
  query: z.string(),
  items: z.array(
    z.object({
      name: z.string(),
      author: z.string(),
      hasScriptIcon: z.boolean().default(false),
      featured: z.boolean().default(false),
    })
  ),
  mode: z.enum(["multi_alert", "spotlight_pick"]),
  alertRows: z.array(z.number()).default([0, 1, 2]),
  targetRow: z.number().default(0),
});

export const TvIndicatorSettingsVisualSchema = z.object({
  kind: z.literal("tv_indicator_settings"),
  symbol: z.string().default("XAUUSD"),
  symbolTitle: z.string().default("Gold Spot / U.S. Dollar · 5 · OANDA"),
  indicatorLabel: z.string().default("UT Bot Alerts 1 10"),
  modalTitle: z.string().default("UT Bot Alerts"),
  fields: z.array(
    z.object({
      label: z.string(),
      value: z.string(),
      type: z.enum(["input", "checkbox"]).default("input"),
      checked: z.boolean().optional(),
    })
  ),
  openModalAtSec: z.number().default(2.4),
  seed: z.number().default(77),
});

/** Generic scene for ANY mobile app / web screenshot with zoom + spotlight */
export const ScreenshotSpotlightVisualSchema = z.object({
  kind: z.literal("screenshot_spotlight"),
  imageSrc: z.string(),
  focusBox: z
    .object({
      xPct: z.number(),
      yPct: z.number(),
      wPct: z.number(),
      hPct: z.number(),
      color: z.enum(["gold", "red", "green", "blue"]).default("gold"),
    })
    .optional(),
  zoomScale: z.number().default(1.2),
  startZoomSec: z.number().default(0.8),
});

/** Generic scene for educational / infographic / tip cards */
export const ConceptCardsVisualSchema = z.object({
  kind: z.literal("concept_cards"),
  cards: z.array(
    z.object({
      icon: z.string().default("✦"),
      title: z.string(),
      subtitle: z.string().optional(),
      accent: z.enum(["gold", "green", "red", "blue"]).default("gold"),
    })
  ),
});

export const SceneVisualSchema = z.discriminatedUnion("kind", [
  TvChartPanVisualSchema,
  TvIndicatorSearchVisualSchema,
  TvSearchResultsVisualSchema,
  TvIndicatorSettingsVisualSchema,
  ScreenshotSpotlightVisualSchema,
  ConceptCardsVisualSchema,
]);

export const EndCardSchema = z.object({
  eyebrow: z.string().default("VIDEO SAU"),
  title: z.string(),
  ctaText: z.string(),
  appearAtSec: z.number().default(2.8),
  confetti: z.boolean().default(true),
});

export const SceneSchema = z.object({
  id: z.string(),
  /** Top badge like "BƯỚC 1" or "CẢNH BÁO" */
  stepBadge: z.string().optional(),
  stepBadgeVariant: z.enum(["gold", "red", "green", "blue"]).default("gold"),
  /** Header title lines (1 or 2 lines). First line is gold on hook if hookStyle=true */
  titleLines: z.array(z.string()).min(1).max(2),
  hookTitleStyle: z.boolean().default(false),
  /** Background mood */
  mood: z.enum(["navy", "warning"]).default("navy"),
  /** Transition coming INTO this scene */
  transitionIn: z.enum(["none", "whip_left", "fade"]).default("whip_left"),
  /** Spoken Vietnamese narration for this scene */
  narration: z.string(),
  /** Keywords to highlight in yellow inside subtitles */
  highlightWords: z.array(z.string()).default([]),
  /** Optional floating callout pill */
  callout: CalloutBadgeSchema.optional(),
  /** Optional compliance disclaimer at bottom */
  disclaimer: z.string().optional(),
  /** Optional end card overlay (CTA for next episode) */
  endCard: EndCardSchema.optional(),
  /** Visual component specification */
  visual: SceneVisualSchema,
  /** Sound effects scheduled relative to scene start */
  sfx: z.array(SfxCueSchema).default([]),

  /** Optional per-scene real voiceover file override */
  customAudioFile: z.string().optional(),

  // --- Populated automatically by the TTS / real-voice alignment pipeline ---
  audioFile: z.string().optional(),
  durationMs: z.number().optional(),
  subtitles: z.array(SubtitleChunkSchema).default([]),
});

export const VideoProjectSchema = z.object({
  id: z.string(),
  title: z.string(),
  channelHandle: z.string().default("@minhanhtradefx"),
  fps: z.number().default(30),
  width: z.number().default(1080),
  height: z.number().default(1920),
  voice: z
    .object({
      provider: z
        .enum(["vieneu-rust", "edge-tts", "custom-audio", "elevenlabs", "gemini"])
        .default("vieneu-rust"),
      voiceId: z.string().default("truc_ly"),
      vieneuModel: z.string().default("q8"),
      speed: z.number().default(1.12),
      style: z
        .enum(["auto", "tu_nhien", "tin_tuc", "doc_truyen"])
        .default("auto"),
      rate: z.string().default("+14%"),
      pitch: z.string().default("+0Hz"),
      customAudioPath: z.string().optional(),
      whisperModel: z.string().default("small"),
      enhanceAudio: z.boolean().default(true),
    })
    .default({
      provider: "vieneu-rust",
      voiceId: "truc_ly",
      vieneuModel: "q8",
      speed: 1.12,
      style: "auto",
      rate: "+14%",
      pitch: "+0Hz",
      whisperModel: "small",
      enhanceAudio: true,
    }),
  bgm: z
    .object({
      file: z.string().default("audio/bgm_inspire.wav"),
      volume: z.number().default(0.14),
    })
    .default({
      file: "audio/bgm_inspire.wav",
      volume: 0.14,
    }),
  scenes: z.array(SceneSchema).min(1),
});

export type VideoProject = z.infer<typeof VideoProjectSchema>;
export type SceneConfig = z.infer<typeof SceneSchema>;
export type SceneVisual = z.infer<typeof SceneVisualSchema>;
export type SubtitleChunk = z.infer<typeof SubtitleChunkSchema>;
