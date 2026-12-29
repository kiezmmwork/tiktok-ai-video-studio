import React, { useMemo } from "react";
import {
  interpolate,
  spring,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import {
  BarChart2,
  Bookmark,
  Camera,
  ChevronDown,
  ChevronLeft,
  ChevronRight,
  CirclePlus,
  CloudCheck,
  Crosshair,
  FileText,
  Flame,
  LineChart,
  Menu,
  Search,
  Settings,
  ShoppingBag,
  Sparkles,
  Star,
  Store,
  TrendingUp,
  Trophy,
  X,
} from "lucide-react";
import { FONT_FAMILY } from "./FontSetup";
import { COLORS } from "./Overlays";
import type { SceneVisual } from "../schema/videoSchema";

type TvChartPanVisual = Extract<SceneVisual, { kind: "tv_chart_pan" }>;
type TvIndicatorSearchVisual = Extract<
  SceneVisual,
  { kind: "tv_indicator_search" }
>;
type TvSearchResultsVisual = Extract<
  SceneVisual,
  { kind: "tv_search_results" }
>;
type TvIndicatorSettingsVisual = Extract<
  SceneVisual,
  { kind: "tv_indicator_settings" }
>;

interface Candle {
  open: number;
  close: number;
  high: number;
  low: number;
  signal?: "Buy" | "Sell";
}

function seededRand(seed: number) {
  let s = seed % 2147483647;
  if (s <= 0) s += 2147483646;
  return () => {
    s = (s * 16807) % 2147483647;
    return (s - 1) / 2147483646;
  };
}

function generateCandles(
  count: number,
  seed: number,
  basePrice: number,
  noisySignals: boolean
): Candle[] {
  const rand = seededRand(seed);
  const candles: Candle[] = [];
  let price = basePrice;
  let trend = 0;

  for (let i = 0; i < count; i++) {
    if (i % 7 === 0) {
      trend = (rand() - 0.48) * 4.5;
    }
    const delta = trend + (rand() - 0.5) * 9.5;
    const open = price;
    const close = open + delta;
    const wickUp = rand() * 5.5 + 0.8;
    const wickDown = rand() * 5.5 + 0.8;
    const high = Math.max(open, close) + wickUp;
    const low = Math.min(open, close) - wickDown;
    candles.push({ open, close, high, low });
    price = close;
  }

  // Place Buy / Sell signals at realistic swing points (or chaotic noisy clusters)
  if (noisySignals) {
    let lastSide: "Buy" | "Sell" = "Sell";
    for (let i = 2; i < count - 2; i++) {
      if (i % 3 === 0 || (i % 5 === 1 && rand() > 0.35)) {
        lastSide = lastSide === "Buy" ? "Sell" : "Buy";
        candles[i].signal = lastSide;
      }
    }
  } else {
    let lastSide: "Buy" | "Sell" = "Sell";
    for (let i = 4; i < count - 4; i += 6) {
      // Find local extremum in window
      let bestIdx = i;
      for (let j = i - 2; j <= i + 2; j++) {
        if (lastSide === "Sell" && candles[j].low < candles[bestIdx].low) {
          bestIdx = j;
        }
        if (lastSide === "Buy" && candles[j].high > candles[bestIdx].high) {
          bestIdx = j;
        }
      }
      lastSide = lastSide === "Buy" ? "Sell" : "Buy";
      candles[bestIdx].signal = lastSide;
    }
  }

  return candles;
}

const TvTopToolbar: React.FC<{
  symbol: string;
  timeframe: string;
  mode?: "standard" | "save_layout";
  highlightIndicators?: boolean;
  highlightSave?: boolean;
}> = ({
  symbol,
  timeframe,
  mode = "standard",
  highlightIndicators = false,
  highlightSave = false,
}) => {
  if (mode === "save_layout") {
    return (
      <div
        style={{
          height: 82,
          borderBottom: "2px solid #E2E8F0",
          backgroundColor: "#FFFFFF",
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
          padding: "0 20px",
          fontFamily: FONT_FAMILY,
          color: "#0F172A",
          position: "relative",
          zIndex: 5,
        }}
      >
        <div style={{ display: "flex", alignItems: "center", gap: 18 }}>
          <div
            style={{
              display: "flex",
              alignItems: "center",
              gap: 10,
              padding: "8px 16px",
              borderRadius: 12,
              border: highlightSave ? "4px solid #F59E0B" : "2px solid transparent",
              backgroundColor: highlightSave ? "#FEF3C7" : "transparent",
              boxShadow: highlightSave ? "0 0 24px rgba(245,158,11,0.55)" : "none",
            }}
          >
            <div style={{ display: "flex", flexDirection: "column", lineHeight: 1.1 }}>
              <span style={{ fontSize: 22, fontWeight: 700, color: "#0F172A" }}>
                Unnamed
              </span>
              <span style={{ fontSize: 16, fontWeight: 600, color: "#2563EB" }}>
                Save
              </span>
            </div>
            <ChevronDown size={20} color="#475569" />
          </div>
          <Camera size={28} color="#334155" />
          <Settings size={28} color="#334155" />
          <CloudCheck size={28} color="#334155" />
        </div>

        <div style={{ display: "flex", alignItems: "center", gap: 14 }}>
          <span style={{ fontSize: 22, fontWeight: 700, color: "#0F172A" }}>
            Trade
          </span>
          <div
            style={{
              backgroundColor: "#0F172A",
              color: "#FFFFFF",
              padding: "10px 20px",
              borderRadius: 999,
              fontSize: 20,
              fontWeight: 700,
            }}
          >
            Upgrade
          </div>
        </div>
      </div>
    );
  }

  return (
    <div
      style={{
        height: 82,
        borderBottom: "2px solid #E2E8F0",
        backgroundColor: "#FFFFFF",
        display: "flex",
        alignItems: "center",
        justifyContent: "space-between",
        padding: "0 20px",
        fontFamily: FONT_FAMILY,
        color: "#0F172A",
        position: "relative",
        zIndex: 5,
      }}
    >
      <div style={{ display: "flex", alignItems: "center", gap: 16 }}>
        <div style={{ position: "relative" }}>
          <Menu size={30} color="#1E293B" />
          <div
            style={{
              position: "absolute",
              top: -8,
              right: -10,
              width: 24,
              height: 24,
              borderRadius: 999,
              backgroundColor: "#EF4444",
              color: "#FFF",
              fontSize: 14,
              fontWeight: 800,
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
            }}
          >
            2
          </div>
        </div>
        <span style={{ fontSize: 24, fontWeight: 800, letterSpacing: "0.01em" }}>
          {symbol}
        </span>
        <CirclePlus size={26} color="#475569" />
        <span style={{ fontSize: 22, fontWeight: 700, color: "#1E293B" }}>
          {timeframe}
        </span>
        <BarChart2 size={26} color="#475569" />
      </div>

      <div
        style={{
          display: "flex",
          alignItems: "center",
          gap: 8,
          padding: "8px 14px",
          borderRadius: 12,
          backgroundColor: highlightIndicators ? "#FEF3C7" : "transparent",
          border: highlightIndicators
            ? "4px solid #F59E0B"
            : "2px solid transparent",
          boxShadow: highlightIndicators
            ? "0 0 24px rgba(245, 158, 11, 0.55)"
            : "none",
        }}
      >
        <LineChart size={26} color="#0F172A" />
        <span style={{ fontSize: 22, fontWeight: 700, color: "#0F172A" }}>
          Indicators
        </span>
      </div>
    </div>
  );
};

export const CandlestickSvg: React.FC<{
  candles: Candle[];
  panPx: number;
  width: number;
  height: number;
  showSignals: boolean;
}> = ({ candles, panPx, width, height, showSignals }) => {
  const chartW = width - 122;
  const chartH = height - 64;
  const candleSpacing = 22;

  const { minP, maxP } = useMemo(() => {
    let mn = Infinity;
    let mx = -Infinity;
    for (const c of candles) {
      if (c.low < mn) mn = c.low;
      if (c.high > mx) mx = c.high;
    }
    const pad = (mx - mn) * 0.14 || 10;
    return { minP: mn - pad, maxP: mx + pad };
  }, [candles]);

  const toY = (p: number) =>
    28 + ((maxP - p) / (maxP - minP)) * (chartH - 56);

  const lastCandle = candles[Math.min(candles.length - 1, 34)];
  const liveY = toY(lastCandle.close);
  const liveIsUp = lastCandle.close >= lastCandle.open;

  const gridRows = 8;
  const times = ["07:00", "08:00", "09:00", "10:00", "11:00", "12:00", "13:00", "14:00"];

  return (
    <svg width={width} height={height} style={{ display: "block", backgroundColor: "#FFFFFF" }}>
      {/* Horizontal gridlines & right price axis */}
      {Array.from({ length: gridRows }, (_, r) => {
        const y = 38 + (r / (gridRows - 1)) * (chartH - 76);
        const priceVal = maxP - (r / (gridRows - 1)) * (maxP - minP);
        return (
          <g key={`row-${r}`}>
            <line
              x1={0}
              y1={y}
              x2={chartW}
              y2={y}
              stroke="#F1F5F9"
              strokeWidth={1.5}
            />
            <text
              x={chartW + 12}
              y={y + 6}
              fill="#64748B"
              fontSize={19}
              fontWeight={600}
              fontFamily={FONT_FAMILY}
            >
              {priceVal.toFixed(3).replace(/\B(?=(\d{3})+(?!\d))/g, ",")}
            </text>
          </g>
        );
      })}

      {/* Vertical gridlines & time axis */}
      {times.map((tm, idx) => {
        const x = 42 + idx * 102 - (panPx % 102);
        if (x < 0 || x > chartW) return null;
        return (
          <g key={`col-${idx}`}>
            <line
              x1={x}
              y1={0}
              x2={x}
              y2={chartH}
              stroke="#F1F5F9"
              strokeWidth={1.5}
            />
            <text
              x={x}
              y={chartH + 34}
              textAnchor="middle"
              fill="#64748B"
              fontSize={18}
              fontWeight={600}
              fontFamily={FONT_FAMILY}
            >
              {tm}
            </text>
          </g>
        );
      })}

      {/* Axis borders */}
      <line x1={chartW} y1={0} x2={chartW} y2={chartH} stroke="#E2E8F0" strokeWidth={1.5} />
      <line x1={0} y1={chartH} x2={width} y2={chartH} stroke="#E2E8F0" strokeWidth={1.5} />

      {/* Clipped candles + signals */}
      <defs>
        <clipPath id="tvChartClip">
          <rect x={0} y={0} width={chartW} height={chartH} />
        </clipPath>
      </defs>

      <g clipPath="url(#tvChartClip)">
        {/* Live price dashed line */}
        <line
          x1={0}
          y1={liveY}
          x2={chartW}
          y2={liveY}
          stroke={liveIsUp ? "#16A34A" : "#EF4444"}
          strokeDasharray="5 5"
          strokeWidth={1.5}
          opacity={0.7}
        />

        {candles.map((c, idx) => {
          const x = 16 + idx * candleSpacing - panPx;
          if (x < -30 || x > chartW + 30) return null;
          const up = c.close >= c.open;
          const color = up ? "#089981" : "#F23645";
          const bodyTop = toY(Math.max(c.open, c.close));
          const bodyBot = toY(Math.min(c.open, c.close));
          const bodyH = Math.max(4, bodyBot - bodyTop);
          const highY = toY(c.high);
          const lowY = toY(c.low);

          return (
            <g key={idx}>
              <line
                x1={x}
                y1={highY}
                x2={x}
                y2={lowY}
                stroke={color}
                strokeWidth={2.4}
              />
              <rect
                x={x - 6.5}
                y={bodyTop}
                width={13}
                height={bodyH}
                fill={color}
                rx={1.5}
              />

              {showSignals && c.signal === "Sell" && (
                <g transform={`translate(${x}, ${highY - 36})`}>
                  <rect
                    x={-28}
                    y={0}
                    width={56}
                    height={28}
                    rx={6}
                    fill="#EF4444"
                  />
                  <polygon points="-6,28 6,28 0,35" fill="#EF4444" />
                  <text
                    x={0}
                    y={20}
                    textAnchor="middle"
                    fill="#FFFFFF"
                    fontSize={16}
                    fontWeight={800}
                    fontFamily={FONT_FAMILY}
                  >
                    Sell
                  </text>
                </g>
              )}

              {showSignals && c.signal === "Buy" && (
                <g transform={`translate(${x}, ${lowY + 10})`}>
                  <polygon points="-6,0 6,0 0,-7" fill="#16A34A" />
                  <rect
                    x={-28}
                    y={0}
                    width={56}
                    height={28}
                    rx={6}
                    fill="#16A34A"
                  />
                  <text
                    x={0}
                    y={20}
                    textAnchor="middle"
                    fill="#FFFFFF"
                    fontSize={16}
                    fontWeight={800}
                    fontFamily={FONT_FAMILY}
                  >
                    Buy
                  </text>
                </g>
              )}
            </g>
          );
        })}
      </g>

      {/* Live Price Pill on right axis */}
      <g transform={`translate(${chartW}, ${liveY - 22})`}>
        <rect
          x={0}
          y={0}
          width={122}
          height={46}
          rx={4}
          fill={liveIsUp ? "#089981" : "#F23645"}
        />
        <text
          x={10}
          y={20}
          fill="#FFFFFF"
          fontSize={18}
          fontWeight={800}
          fontFamily={FONT_FAMILY}
        >
          {lastCandle.close.toFixed(3).replace(/\B(?=(\d{3})+(?!\d))/g, ",")}
        </text>
        <text
          x={10}
          y={39}
          fill="rgba(255,255,255,0.88)"
          fontSize={15}
          fontWeight={600}
          fontFamily={FONT_FAMILY}
        >
          01:12
        </text>
      </g>
    </svg>
  );
};

/** Scene 1 / Step 1 / Step 5 / Warning: Animated TradingView Chart Pan & Zoom */
export const TvChartPanScene: React.FC<{ visual: TvChartPanVisual }> = ({
  visual,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const candles = useMemo(
    () => generateCandles(80, visual.seed, visual.basePrice, visual.noisySignals),
    [visual.seed, visual.basePrice, visual.noisySignals]
  );

  const panPx = frame * 2.4 * visual.panSpeed;

  // Smooth zoom-in camera if zoomTarget is configured
  let zoomScale = 1;
  let origin = "50% 50%";
  let dimOpacity = 0;
  let highlightIndicators = false;
  let highlightSave = false;

  if (visual.zoomTarget && visual.zoomTarget.area !== "none") {
    const startF = Math.round(visual.zoomTarget.startAtSec * fps);
    const zp = spring({
      frame: Math.max(0, frame - startF),
      fps,
      config: { damping: 16, stiffness: 130, mass: 0.9 },
    });
    zoomScale = interpolate(zp, [0, 1], [1, visual.zoomTarget.scale]);
    if (visual.zoomTarget.area === "indicators_btn") {
      origin = "96% 2%";
      highlightIndicators = frame >= startF + 2;
    } else if (visual.zoomTarget.area === "save_layout") {
      origin = "2% 2%";
      highlightSave = frame >= startF + 2;
      dimOpacity = interpolate(zp, [0, 1], [0, 0.45]);
    }
  }

  // Impact flash effect (for warning beat)
  let flashOpacity = 0;
  if (visual.impactAtSec !== undefined) {
    const impF = Math.round(visual.impactAtSec * fps);
    const dt = frame - impF;
    if (dt >= 0 && dt <= 10) {
      flashOpacity = interpolate(dt, [0, 2, 10], [0, 0.65, 0]);
    }
  }

  const isSaveMode = visual.zoomTarget?.area === "save_layout";

  return (
    <div
      style={{
        width: "100%",
        height: "100%",
        position: "relative",
        overflow: "hidden",
        backgroundColor: "#FFFFFF",
      }}
    >
      <div
        style={{
          width: "100%",
          height: "100%",
          transform: `scale(${zoomScale})`,
          transformOrigin: origin,
          display: "flex",
          flexDirection: "column",
        }}
      >
        <TvTopToolbar
          symbol={visual.symbol}
          timeframe={visual.timeframe}
          mode={isSaveMode ? "save_layout" : "standard"}
          highlightIndicators={highlightIndicators}
          highlightSave={highlightSave}
        />

        <div style={{ flex: 1, display: "flex", position: "relative" }}>
          {visual.showLeftToolbar && (
            <div
              style={{
                width: 68,
                borderRight: "2px solid #E2E8F0",
                display: "flex",
                flexDirection: "column",
                alignItems: "center",
                paddingTop: 24,
                gap: 30,
                color: "#475569",
                backgroundColor: "#FFFFFF",
                zIndex: 3,
              }}
            >
              <Crosshair size={28} />
              <TrendingUp size={28} />
              <LineChart size={28} />
              <BarChart2 size={28} />
              <Sparkles size={28} />
              <Bookmark size={28} />
            </div>
          )}

          <div style={{ flex: 1, position: "relative" }}>
            {visual.showPriceHeader && (
              <div
                style={{
                  position: "absolute",
                  top: 16,
                  left: 18,
                  zIndex: 4,
                  fontFamily: FONT_FAMILY,
                  pointerEvents: "none",
                }}
              >
                <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
                  <div
                    style={{
                      width: 22,
                      height: 22,
                      borderRadius: 999,
                      backgroundColor: "#EAB308",
                    }}
                  />
                  <span style={{ fontSize: 22, fontWeight: 700, color: "#0F172A" }}>
                    {visual.symbolTitle}
                  </span>
                </div>
                <div style={{ display: "flex", alignItems: "center", gap: 10, marginTop: 10 }}>
                  <div
                    style={{
                      border: "2px solid #EF4444",
                      borderRadius: 8,
                      padding: "4px 12px",
                      backgroundColor: "rgba(255,255,255,0.92)",
                    }}
                  >
                    <div style={{ fontSize: 18, fontWeight: 800, color: "#EF4444" }}>
                      {visual.basePrice.toFixed(3)}
                    </div>
                    <div style={{ fontSize: 13, fontWeight: 700, color: "#EF4444" }}>
                      SELL
                    </div>
                  </div>
                  <span style={{ fontSize: 16, fontWeight: 600, color: "#64748B" }}>
                    13.0
                  </span>
                  <div
                    style={{
                      border: "2px solid #2563EB",
                      borderRadius: 8,
                      padding: "4px 12px",
                      backgroundColor: "rgba(255,255,255,0.92)",
                    }}
                  >
                    <div style={{ fontSize: 18, fontWeight: 800, color: "#2563EB" }}>
                      {(visual.basePrice + 0.13).toFixed(3)}
                    </div>
                    <div style={{ fontSize: 13, fontWeight: 700, color: "#2563EB" }}>
                      BUY
                    </div>
                  </div>
                </div>
                <div style={{ fontSize: 16, fontWeight: 600, color: "#64748B", marginTop: 8 }}>
                  Vol · Ticks
                </div>
              </div>
            )}

            <CandlestickSvg
              candles={candles}
              panPx={panPx}
              width={visual.showLeftToolbar ? 788 : 856}
              height={1246}
              showSignals={visual.showSignals}
            />
          </div>
        </div>

        {/* Dim overlay below top bar when spotlighting Save Layout */}
        {dimOpacity > 0.01 && (
          <div
            style={{
              position: "absolute",
              top: 82,
              left: 0,
              right: 0,
              bottom: 0,
              backgroundColor: `rgba(8, 12, 24, ${dimOpacity})`,
              pointerEvents: "none",
              zIndex: 4,
            }}
          />
        )}
      </div>

      {flashOpacity > 0 && (
        <div
          style={{
            position: "absolute",
            inset: 0,
            backgroundColor: `rgba(255, 255, 255, ${flashOpacity})`,
            pointerEvents: "none",
            zIndex: 30,
          }}
        />
      )}
    </div>
  );
};

/** Step 2a: Indicators sheet with realistic animated typing */
export const TvIndicatorSearchScene: React.FC<{
  visual: TvIndicatorSearchVisual;
}> = ({ visual }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const startF = Math.round(visual.typingStartSec * fps);
  const durF = Math.max(8, Math.round(visual.typingDurationSec * fps));
  const progress = interpolate(frame, [startF, startF + durF], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const charCount = Math.round(progress * visual.query.length);
  const typed = visual.query.slice(0, charCount);
  const showCaret = Math.floor(frame / 10) % 2 === 0;

  const sections = [
    {
      label: "PERSONAL",
      rows: [{ icon: ShoppingBag, name: "Purchased" }],
    },
    {
      label: "BUILT-IN",
      rows: [
        { icon: TrendingUp, name: "Technicals" },
        { icon: BarChart2, name: "Fundamentals" },
      ],
    },
    {
      label: "COMMUNITY",
      rows: [
        { icon: Bookmark, name: "Editors' picks" },
        { icon: Trophy, name: "Top" },
        { icon: Flame, name: "Trending" },
        { icon: Store, name: "Marketplace" },
      ],
    },
  ];

  return (
    <div
      style={{
        width: "100%",
        height: "100%",
        backgroundColor: "#FFFFFF",
        padding: "42px 36px",
        fontFamily: FONT_FAMILY,
        color: "#0F172A",
        display: "flex",
        flexDirection: "column",
        gap: 26,
      }}
    >
      {/* Sheet header */}
      <div
        style={{
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
        }}
      >
        <span style={{ fontSize: 33, fontWeight: 800 }}>
          Indicators, metrics, and strategies
        </span>
        <X size={34} color="#334155" />
      </div>

      {/* Search bar */}
      <div
        style={{
          display: "flex",
          alignItems: "center",
          gap: 16,
          padding: "20px 26px",
          borderRadius: 18,
          border:
            typed.length > 0 ? "3px solid #2563EB" : "2px solid #CBD5E1",
          backgroundColor: "#F8FAFC",
          fontSize: 30,
          fontWeight: 600,
        }}
      >
        <Search size={30} color="#64748B" />
        <span style={{ color: typed ? "#0F172A" : "#94A3B8" }}>
          {typed || "Search"}
          {typed.length > 0 && showCaret ? (
            <span style={{ color: "#2563EB", fontWeight: 400 }}>|</span>
          ) : null}
        </span>
      </div>

      {/* Menu categories */}
      <div style={{ display: "flex", flexDirection: "column", gap: 34, marginTop: 12 }}>
        {sections.map((sec) => (
          <div key={sec.label} style={{ display: "flex", flexDirection: "column", gap: 18 }}>
            <div
              style={{
                fontSize: 20,
                fontWeight: 700,
                color: "#94A3B8",
                letterSpacing: "0.06em",
              }}
            >
              {sec.label}
            </div>
            {sec.rows.map((row) => {
              const Icon = row.icon;
              return (
                <div
                  key={row.name}
                  style={{
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "space-between",
                    padding: "12px 6px",
                  }}
                >
                  <div style={{ display: "flex", alignItems: "center", gap: 22 }}>
                    <Icon size={34} color="#1E293B" strokeWidth={1.8} />
                    <span style={{ fontSize: 30, fontWeight: 600, color: "#0F172A" }}>
                      {row.name}
                    </span>
                  </div>
                  <ChevronRight size={28} color="#94A3B8" />
                </div>
              );
            })}
          </div>
        ))}
      </div>
    </div>
  );
};

/** Step 2b & Step 3: Search results with either multi-red-box alert or green author spotlight */
export const TvSearchResultsScene: React.FC<{
  visual: TvSearchResultsVisual;
}> = ({ visual }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const isSpotlight = visual.mode === "spotlight_pick";
  const spotProgress = spring({
    frame: Math.max(0, frame - 4),
    fps,
    config: { damping: 16, stiffness: 180, mass: 0.7 },
  });

  return (
    <div
      style={{
        width: "100%",
        height: "100%",
        backgroundColor: "#FFFFFF",
        padding: "36px 28px",
        fontFamily: FONT_FAMILY,
        color: "#0F172A",
        position: "relative",
        overflow: "hidden",
      }}
    >
      {/* Top nav */}
      <div
        style={{
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
          marginBottom: 22,
        }}
      >
        <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
          <ChevronLeft size={34} color="#0F172A" />
          <span style={{ fontSize: 34, fontWeight: 800 }}>Search</span>
        </div>
        <X size={32} color="#334155" />
      </div>

      {/* Filled Search box */}
      <div
        style={{
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
          padding: "16px 22px",
          borderRadius: 16,
          border: "2.5px solid #0F172A",
          marginBottom: 26,
        }}
      >
        <div style={{ display: "flex", alignItems: "center", gap: 14 }}>
          <Search size={28} color="#475569" />
          <span style={{ fontSize: 28, fontWeight: 600 }}>{visual.query}</span>
        </div>
        <div
          style={{
            width: 30,
            height: 30,
            borderRadius: 999,
            backgroundColor: "#334155",
            color: "#FFF",
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
          }}
        >
          <X size={18} />
        </div>
      </div>

      <div
        style={{
          fontSize: 19,
          fontWeight: 700,
          color: "#94A3B8",
          letterSpacing: "0.06em",
          marginBottom: 14,
          paddingLeft: 8,
        }}
      >
        COMMUNITY
      </div>

      {/* Results list */}
      <div style={{ display: "flex", flexDirection: "column", gap: 4, position: "relative" }}>
        {visual.items.map((item, idx) => {
          const isAlertRow =
            visual.mode === "multi_alert" && visual.alertRows.includes(idx);
          const alertOrder = visual.alertRows.indexOf(idx);
          const alertPop = isAlertRow
            ? spring({
                frame: Math.max(0, frame - (10 + alertOrder * 7)),
                fps,
                config: { damping: 14, stiffness: 260, mass: 0.6 },
              })
            : 0;

          const isTarget = isSpotlight && idx === visual.targetRow;

          return (
            <div
              key={idx}
              style={{
                position: "relative",
                display: "flex",
                alignItems: "center",
                justifyContent: "space-between",
                padding: "17px 14px",
                borderRadius: 12,
                backgroundColor: isTarget ? "#FFFFFF" : "transparent",
                zIndex: isTarget ? 25 : 2,
                boxShadow: isTarget
                  ? `0 12px 36px rgba(0,0,0,${0.45 * spotProgress})`
                  : "none",
              }}
            >
              {/* Staggered Red Alert Box */}
              {isAlertRow && alertPop > 0.01 && (
                <div
                  style={{
                    position: "absolute",
                    inset: -2,
                    borderRadius: 14,
                    border: "4.5px solid #EF4444",
                    backgroundColor: "rgba(239, 68, 68, 0.07)",
                    transform: `scale(${interpolate(alertPop, [0, 1], [1.05, 1])})`,
                    opacity: alertPop,
                    pointerEvents: "none",
                  }}
                />
              )}

              <div style={{ display: "flex", alignItems: "center", gap: 14, maxWidth: "56%" }}>
                <Star size={24} color="#64748B" />
                <span
                  style={{
                    fontSize: 25,
                    fontWeight: item.featured ? 700 : 600,
                    color: "#0F172A",
                    whiteSpace: "nowrap",
                    overflow: "hidden",
                    textOverflow: "ellipsis",
                  }}
                >
                  <span style={{ color: "#2563EB" }}>
                    {visual.query}
                  </span>
                  {item.name.slice(visual.query.length)}
                </span>
              </div>

              <div style={{ display: "flex", alignItems: "center", gap: 16 }}>
                <div
                  style={{
                    padding: isTarget ? "8px 16px" : "4px 6px",
                    borderRadius: 10,
                    border: isTarget
                      ? `5px solid ${COLORS.green}`
                      : "2px solid transparent",
                    backgroundColor: isTarget
                      ? "rgba(34, 197, 94, 0.12)"
                      : "transparent",
                    boxShadow: isTarget
                      ? `0 0 22px rgba(34, 197, 94, ${0.55 * spotProgress})`
                      : "none",
                    transform: isTarget
                      ? `scale(${interpolate(spotProgress, [0, 1], [0.92, 1.05])})`
                      : "none",
                  }}
                >
                  <span
                    style={{
                      fontSize: 23,
                      fontWeight: isTarget ? 800 : 600,
                      color: isTarget ? "#15803D" : "#3B82F6",
                    }}
                  >
                    {item.author}
                  </span>
                </div>
                <FileText size={24} color="#64748B" />
              </div>
            </div>
          );
        })}
      </div>

      {/* Full-screen dim overlay for spotlight_pick mode */}
      {isSpotlight && (
        <div
          style={{
            position: "absolute",
            inset: 0,
            backgroundColor: `rgba(8, 12, 24, ${0.72 * spotProgress})`,
            zIndex: 15,
            pointerEvents: "none",
          }}
        />
      )}
    </div>
  );
};

/** Step 4: Chart -> highlight indicator name -> pop crisp vector Settings Modal */
export const TvIndicatorSettingsScene: React.FC<{
  visual: TvIndicatorSettingsVisual;
}> = ({ visual }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const candles = useMemo(
    () => generateCandles(60, visual.seed, 3606, false),
    [visual.seed]
  );

  const highlightStart = Math.round(0.9 * fps);
  const modalStart = Math.round(visual.openModalAtSec * fps);

  const hlPop = spring({
    frame: Math.max(0, frame - highlightStart),
    fps,
    config: { damping: 14, stiffness: 220, mass: 0.7 },
  });
  const modalPop = spring({
    frame: Math.max(0, frame - modalStart),
    fps,
    config: { damping: 14, stiffness: 230, mass: 0.7 },
  });

  const showHighlight = frame >= highlightStart;
  const showModal = frame >= modalStart;

  return (
    <div
      style={{
        width: "100%",
        height: "100%",
        position: "relative",
        overflow: "hidden",
        backgroundColor: "#FFFFFF",
        fontFamily: FONT_FAMILY,
      }}
    >
      <TvTopToolbar symbol={visual.symbol} timeframe="5m" />

      {/* Chart + indicator overlay header */}
      <div style={{ position: "relative", height: 1246 }}>
        <CandlestickSvg
          candles={candles}
          panPx={frame * 1.1}
          width={856}
          height={1246}
          showSignals={true}
        />

        {/* Top-left TradingView legend with indicator row */}
        <div
          style={{
            position: "absolute",
            top: 16,
            left: 20,
            zIndex: 12,
            display: "flex",
            flexDirection: "column",
            gap: 8,
          }}
        >
          <div style={{ fontSize: 21, fontWeight: 700, color: "#0F172A" }}>
            {visual.symbolTitle}
          </div>
          <div style={{ fontSize: 17, fontWeight: 600, color: "#64748B" }}>
            Vol · Ticks
          </div>
          <div
            style={{
              display: "inline-flex",
              alignItems: "center",
              gap: 12,
              padding: "8px 14px",
              borderRadius: 10,
              backgroundColor: showHighlight ? "#FFFFFF" : "rgba(255,255,255,0.85)",
              border: showHighlight
                ? "4.5px solid #F97316"
                : "2px solid transparent",
              boxShadow: showHighlight
                ? "0 0 28px rgba(249, 115, 22, 0.55)"
                : "none",
              transform: showHighlight
                ? `scale(${interpolate(hlPop, [0, 1], [0.95, 1.06])})`
                : "none",
              transformOrigin: "left center",
              zIndex: 20,
            }}
          >
            <span style={{ fontSize: 22, fontWeight: 800, color: "#0F172A" }}>
              {visual.indicatorLabel}
            </span>
            <span style={{ fontSize: 20, fontWeight: 700, color: "#16A34A" }}>
              1.000
            </span>
            <span style={{ fontSize: 20, fontWeight: 700, color: "#EF4444" }}>
              0.000
            </span>
          </div>
        </div>

        {/* Dim backdrop when highlight or modal active */}
        {(showHighlight || showModal) && (
          <div
            style={{
              position: "absolute",
              inset: 0,
              backgroundColor: `rgba(8, 12, 24, ${
                showModal ? 0.58 * modalPop : 0.45 * hlPop
              })`,
              zIndex: 10,
            }}
          />
        )}

        {/* Crisp Vector TradingView Settings Modal */}
        {showModal && (
          <div
            style={{
              position: "absolute",
              top: 290,
              left: 48,
              right: 48,
              backgroundColor: "#FFFFFF",
              borderRadius: 24,
              padding: "32px 34px",
              boxShadow: "0 30px 70px rgba(0, 0, 0, 0.55)",
              zIndex: 30,
              transform: `scale(${modalPop})`,
              opacity: modalPop,
            }}
          >
            <div
              style={{
                display: "flex",
                alignItems: "center",
                justifyContent: "space-between",
                marginBottom: 22,
              }}
            >
              <span style={{ fontSize: 32, fontWeight: 800, color: "#0F172A" }}>
                {visual.modalTitle}
              </span>
              <X size={30} color="#64748B" />
            </div>

            {/* Tabs */}
            <div
              style={{
                display: "flex",
                gap: 28,
                borderBottom: "2px solid #E2E8F0",
                marginBottom: 26,
              }}
            >
              {["Inputs", "Style", "Visibility"].map((tab, i) => (
                <div
                  key={tab}
                  style={{
                    fontSize: 24,
                    fontWeight: i === 0 ? 800 : 600,
                    color: i === 0 ? "#0F172A" : "#64748B",
                    paddingBottom: 14,
                    borderBottom:
                      i === 0 ? "4px solid #0F172A" : "4px solid transparent",
                  }}
                >
                  {tab}
                </div>
              ))}
            </div>

            {/* Fields */}
            <div style={{ display: "flex", flexDirection: "column", gap: 22 }}>
              {visual.fields.map((field, idx) =>
                field.type === "checkbox" ? (
                  <div
                    key={idx}
                    style={{ display: "flex", alignItems: "center", gap: 14, marginTop: 6 }}
                  >
                    <div
                      style={{
                        width: 28,
                        height: 28,
                        borderRadius: 6,
                        border: "2.5px solid #94A3B8",
                        backgroundColor: field.checked ? "#2563EB" : "#FFFFFF",
                      }}
                    />
                    <span style={{ fontSize: 22, fontWeight: 600, color: "#1E293B" }}>
                      {field.label}
                    </span>
                  </div>
                ) : (
                  <div
                    key={idx}
                    style={{
                      display: "flex",
                      alignItems: "center",
                      justifyContent: "space-between",
                      gap: 16,
                    }}
                  >
                    <span style={{ fontSize: 22, fontWeight: 600, color: "#1E293B" }}>
                      {field.label}
                    </span>
                    <div
                      style={{
                        width: 140,
                        padding: "12px 16px",
                        borderRadius: 10,
                        border: "2px solid #CBD5E1",
                        fontSize: 24,
                        fontWeight: 700,
                        color: "#0F172A",
                        backgroundColor: "#F8FAFC",
                      }}
                    >
                      {field.value}
                    </div>
                  </div>
                )
              )}
            </div>

            {/* Footer buttons */}
            <div
              style={{
                display: "flex",
                alignItems: "center",
                justifyContent: "space-between",
                marginTop: 34,
                paddingTop: 22,
                borderTop: "2px solid #E2E8F0",
              }}
            >
              <span style={{ fontSize: 22, fontWeight: 600, color: "#475569" }}>
                Defaults ▾
              </span>
              <div style={{ display: "flex", gap: 14 }}>
                <div
                  style={{
                    padding: "12px 26px",
                    borderRadius: 12,
                    border: "2px solid #CBD5E1",
                    fontSize: 23,
                    fontWeight: 700,
                    color: "#0F172A",
                  }}
                >
                  Cancel
                </div>
                <div
                  style={{
                    padding: "12px 32px",
                    borderRadius: 12,
                    backgroundColor: "#0F172A",
                    fontSize: 23,
                    fontWeight: 700,
                    color: "#FFFFFF",
                  }}
                >
                  Ok
                </div>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};
