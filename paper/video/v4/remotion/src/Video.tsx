import React from "react";
import { AbsoluteFill, Img, interpolate, Easing, useCurrentFrame, useVideoConfig } from "remotion";
import "./fonts";
import { C, F, WIN, APP_SCALE, ASSET, CANVAS, BEZEL } from "./theme";
import { HookCard, FindingsCard, EndCard } from "./Cards";

// ---------- timeline types (all times in seconds, boxes in 1280x720 CSS px of the app) ----------
type Box = { x: number; y: number; w: number; h: number };
type Push = { t0: number; t1: number; t2: number; t3: number; box: Box; scale: number };
type Hl = { t0: number; t1: number; box: Box; dim?: boolean };
type Pt = { t: number; x: number; y: number; click?: boolean };
type Seg = { t0: number; t1: number; f0: number; f1: number };
type Map = { t0: number; t1: number; s0: number; s1: number };
export type Shot = {
  id: string; start: number; end: number; kind: "still" | "scroll" | "clip" | "hook" | "findings" | "end";
  src?: string; dir?: string; segs?: Seg[]; frames?: { n: string; ts: number }[]; map?: Map[];
  push?: Push[]; hl?: Hl[]; cursor?: Pt[]; fadeIn?: number; chip?: { t0: number; t1: number; text: string; from?: number; to?: number };
  props?: Record<string, unknown>;
};
export type Timeline = {
  fps: number; duration: number; shots: Shot[]; wipes: number[]; chapters: { t: number; label: string }[];
  captions: { t0: number; t1: number; text: string }[]; showCaptions?: boolean;
  look?: { canvas?: string; bezel?: number; ring?: string; y?: number; nav?: boolean };
};

const ease = Easing.bezier(0.65, 0, 0.35, 1);
const easeOut = Easing.bezier(0.16, 1, 0.3, 1);
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const lerp = (t: number, a: number[], b: number[], e = ease) => interpolate(t, a, b, { ...clamp, easing: e });

// ---------- app content ----------
const scrollFrame = (t: number, segs: Seg[]) => {
  let f = segs[0].f0;
  for (const s of segs) {
    if (t >= s.t1) f = s.f1;
    else if (t >= s.t0) { f = Math.round(lerp(t, [s.t0, s.t1], [s.f0, s.f1])); break; }
    else break;
  }
  return f;
};
const clipFrame = (t: number, sh: Shot) => {
  const m = sh.map!; let src = m[0].s0;
  for (const s of m) { if (t >= s.t1) src = s.s1; else if (t >= s.t0) { src = interpolate(t, [s.t0, s.t1], [s.s0, s.s1], clamp); break; } else break; }
  const fr = sh.frames!; let lo = 0, hi = fr.length - 1;
  while (lo < hi) { const mid = (lo + hi + 1) >> 1; if (fr[mid].ts <= src) lo = mid; else hi = mid - 1; }
  return fr[lo].n;
};

const AppContent: React.FC<{ sh: Shot; t: number }> = ({ sh, t }) => {
  let src = "";
  if (sh.kind === "still") src = ASSET + sh.src;
  if (sh.kind === "scroll") src = ASSET + `${sh.dir}/s${String(scrollFrame(t, sh.segs!)).padStart(4, "0")}.jpg`;
  if (sh.kind === "clip") src = ASSET + `${sh.dir}/${clipFrame(t, sh)}`;
  // push-in transform
  let scale = 1, ox = 640, oy = 360;
  for (const p of sh.push || []) {
    if (t >= p.t0 && t <= p.t3) {
      const k = t < p.t1 ? lerp(t, [p.t0, p.t1], [0, 1]) : t > p.t2 ? lerp(t, [p.t2, p.t3], [1, 0]) : 1;
      scale = 1 + (p.scale - 1) * k;
      ox = p.box.x + p.box.w / 2; oy = p.box.y + p.box.h / 2;
    }
  }
  // keep the scaled view inside the app area: translate so the focus point moves toward centre but never shows edges
  const tx = Math.max(Math.min((640 - ox) * (scale - 1), 0 + (scale - 1) * 640), -(scale - 1) * 640);
  const ty = Math.max(Math.min((360 - oy) * (scale - 1), (scale - 1) * 360), -(scale - 1) * 360);
  return (
    <div style={{ position: "absolute", inset: 0, transformOrigin: "50% 50%", transform: `translate(${tx * APP_SCALE}px, ${ty * APP_SCALE}px) scale(${scale})` }}>
      <Img src={src} style={{ width: WIN.w, height: WIN.h, display: "block" }} />
      {LOOK.nav && <div style={{ position: "absolute", left: 64 * APP_SCALE, top: 16 * APP_SCALE, width: 1152 * APP_SCALE, height: 64 * APP_SCALE, borderRadius: 18 * APP_SCALE,
        boxShadow: `0 ${14 * APP_SCALE}px ${36 * APP_SCALE}px rgba(0,0,0,.65), 0 ${4 * APP_SCALE}px ${10 * APP_SCALE}px rgba(0,0,0,.45)`, pointerEvents: "none" }} />}
      <Highlights sh={sh} t={t} />
      <Cursor sh={sh} t={t} />
    </div>
  );
};

const Chip: React.FC<{ sh: Shot; t: number }> = ({ sh, t }) => {
  const c = sh.chip; if (!c) return null;
  const a = lerp(t, [c.t0, c.t0 + 0.3, c.t1 - 0.2, c.t1], [0, 1, 1, 0]); if (a <= 0) return null;
  const secs = Math.round(interpolate(t, [c.t0, c.t1], [c.from || 0, c.to || 0], clamp));
  return (
    <div style={{ position: "absolute", right: 28, top: 24, opacity: a, background: C.charcoal, color: C.onPage, borderRadius: 6, padding: "10px 18px",
      fontFamily: F.mono, fontSize: 24, display: "flex", gap: 14, alignItems: "center" }}>
      <span style={{ fontFamily: F.sans, fontWeight: 600, fontSize: 17, letterSpacing: 2, textTransform: "uppercase", color: C.lime }}>{c.text}</span>
      <span>0:{String(secs).padStart(2, "0")}</span>
      <span style={{ fontFamily: F.sans, fontSize: 17, color: "#C9D2C4" }}>sped up</span>
    </div>
  );
};

const Highlights: React.FC<{ sh: Shot; t: number }> = ({ sh, t }) => (
  <>
    {(sh.hl || []).map((h, i) => {
      const a = lerp(t, [h.t0, h.t0 + 0.35, h.t1 - 0.3, h.t1], [0, 1, 1, 0]);
      if (a <= 0) return null;
      const pad = 8, b = h.box, s = APP_SCALE;
      const x = (b.x - pad) * s, y = (b.y - pad) * s, w = (b.w + 2 * pad) * s, hh = (b.h + 2 * pad) * s;
      const draw = lerp(t, [h.t0, h.t0 + 0.45], [0, 1], easeOut);
      const per = 2 * (w + hh);
      return (
        <svg key={i} style={{ position: "absolute", left: 0, top: 0, width: WIN.w, height: WIN.h, overflow: "visible" }}>
          {h.dim !== false && (
            <path fillRule="evenodd" fill={`rgba(11,46,34,${0.28 * a})`}
              d={`M0 0H${WIN.w}V${WIN.h}H0Z M${x + 14} ${y}H${x + w - 14}Q${x + w} ${y} ${x + w} ${y + 14}V${y + hh - 14}Q${x + w} ${y + hh} ${x + w - 14} ${y + hh}H${x + 14}Q${x} ${y + hh} ${x} ${y + hh - 14}V${y + 14}Q${x} ${y} ${x + 14} ${y}Z`} />
          )}
          <rect x={x} y={y} width={w} height={hh} rx={14} fill="none" stroke={C.lime} strokeWidth={4}
            strokeDasharray={per} strokeDashoffset={per * (1 - draw)} opacity={a} />
        </svg>
      );
    })}
  </>
);

const Cursor: React.FC<{ sh: Shot; t: number }> = ({ sh, t }) => {
  const pts = sh.cursor; if (!pts || pts.length === 0) return null;
  const first = pts[0].t, last = pts[pts.length - 1].t;
  const vis = lerp(t, [first - 0.25, first, last + 0.6, last + 0.9], [0, 1, 1, 0]);
  if (vis <= 0) return null;
  let x = pts[0].x, y = pts[0].y;
  for (let i = 1; i < pts.length; i++) {
    const a = pts[i - 1], b = pts[i]; const dur = Math.min(0.9, Math.max(0.45, (b.t - a.t) * 0.8));
    if (t >= b.t) { x = b.x; y = b.y; }
    else if (t > b.t - dur) {
      const k = lerp(t, [b.t - dur, b.t], [0, 1]);
      const mx = (a.x + b.x) / 2, my = Math.min(a.y, b.y) - Math.abs(b.x - a.x) * 0.12; // gentle arc
      x = (1 - k) * (1 - k) * a.x + 2 * (1 - k) * k * mx + k * k * b.x;
      y = (1 - k) * (1 - k) * a.y + 2 * (1 - k) * k * my + k * k * b.y; break;
    } else break;
  }
  const ripples = pts.filter(p => p.click && t >= p.t && t < p.t + 0.6);
  const press = pts.some(p => p.click && t >= p.t - 0.08 && t < p.t + 0.12) ? 0.88 : 1;
  return (
    <>
      {ripples.map((p, i) => {
        const k = (t - p.t) / 0.6;
        return <div key={i} style={{ position: "absolute", left: p.x * APP_SCALE - 30, top: p.y * APP_SCALE - 30, width: 60, height: 60, borderRadius: 30,
          border: `5px solid ${C.lime}`, opacity: 1 - k, transform: `scale(${0.6 + 1.2 * easeOut(k)})` }} />;
      })}
      <svg width={44} height={44} viewBox="0 0 24 24" style={{ position: "absolute", left: x * APP_SCALE - 6, top: y * APP_SCALE - 4, opacity: vis, transform: `scale(${press})`, transformOrigin: "6px 4px" }}>
        <path d="M4 2l15 10.5-6.6 1.2 3.9 7.3-2.9 1.5-3.9-7.4L4 20z" fill="#fff" stroke="#111" strokeWidth={1.3} strokeLinejoin="round" />
      </svg>
    </>
  );
};

// ---------- frame ----------
export const LOOK = { canvas: CANVAS, bezel: BEZEL, ring: "", nav: true };
const Window: React.FC<{ children: React.ReactNode; chapter: string; chapterK: number }> = ({ children, chapter, chapterK }) => {
  const bz = LOOK.bezel;
  return (
  <div style={{ position: "absolute", left: WIN.x - bz, top: WIN.y, width: WIN.w + 2 * bz, height: WIN.bar + WIN.h + bz, borderRadius: WIN.r, overflow: "hidden", background: C.charcoal,
    boxShadow: LOOK.ring ? `0 0 0 2px ${LOOK.ring}` : undefined }}>
    <div style={{ height: WIN.bar, display: "flex", alignItems: "center", padding: "0 20px", gap: 16, color: C.onPage }}>
      <div style={{ display: "flex", gap: 8 }}>{[0, 1, 2].map(i => <div key={i} style={{ width: 11, height: 11, borderRadius: 6, background: "#4A504A" }} />)}</div>
      <div style={{ flex: 1, display: "flex", justifyContent: "center" }}>
        <div style={{ fontFamily: F.mono, fontSize: 16, color: "#C9D2C4", background: C.charcoalRaised, borderRadius: 6, padding: "3px 18px", letterSpacing: 0.2 }}>
          <span style={{ color: "#8E988C" }}>https://</span>vistadex-app.pages.dev
        </div>
      </div>
      <div style={{ width: 260, textAlign: "right", fontFamily: F.sans, fontWeight: 600, fontSize: 15, letterSpacing: 2.2, textTransform: "uppercase", color: C.lime, opacity: chapterK }}>{chapter}</div>
    </div>
    <div style={{ position: "relative", marginLeft: bz, width: WIN.w, height: WIN.h, overflow: "hidden", background: C.page, borderRadius: bz ? 10 : 0 }}>{children}</div>
  </div>
  );
};

const Captions: React.FC<{ tl: Timeline; t: number }> = ({ tl, t }) => {
  const c = tl.captions.find(c => t >= c.t0 && t < c.t1);
  if (!c || tl.showCaptions === false) return null;
  const a = lerp(t, [c.t0, c.t0 + 0.12, c.t1 - 0.12, c.t1], [0, 1, 1, 0]);
  return (
    <div style={{ position: "absolute", left: WIN.x, width: WIN.w, bottom: 1080 - (WIN.y + WIN.bar + WIN.h) + 26, display: "flex", justifyContent: "center", opacity: a }}>
      <div style={{ fontFamily: F.sans, fontWeight: 500, fontSize: 30, lineHeight: 1.3, color: C.onPage, textAlign: "center", maxWidth: 1240, whiteSpace: "pre-line",
        background: "rgba(35,38,35,0.92)", borderRadius: 10, padding: "10px 24px" }}>{c.text}</div>
    </div>
  );
};

const LimeWipe: React.FC<{ t: number; at: number }> = ({ t, at }) => {
  const d = 0.6; if (t < at - d / 2 || t > at + d / 2) return null;
  const k = (t - (at - d / 2)) / d;
  const a = k < 0.5 ? 0 : ease((k - 0.5) * 2), b = k < 0.5 ? ease(k * 2) : 1;
  return <div style={{ position: "absolute", left: WIN.x + a * WIN.w, width: (b - a) * WIN.w, top: WIN.y + WIN.bar, height: WIN.h, background: C.lime,
    borderBottomLeftRadius: a < 0.01 ? WIN.r : 0, borderBottomRightRadius: b > 0.99 ? WIN.r : 0 }} />;
};

export const Demo: React.FC<{ tl: Timeline }> = ({ tl }) => {
  const frame = useCurrentFrame(); const { fps } = useVideoConfig(); const t = frame / fps;
  const lk = tl.look || {}; LOOK.canvas = lk.canvas || CANVAS; LOOK.bezel = lk.bezel ?? BEZEL; LOOK.ring = lk.ring || ""; LOOK.nav = lk.nav ?? true; WIN.y = lk.y ?? 22;
  const visible = tl.shots.filter(s => t >= s.start - (s.fadeIn || 0) && t < s.end);
  const ch = [...tl.chapters].reverse().find(c => t >= c.t);
  const chK = ch ? lerp(t, [ch.t, ch.t + 0.5], [0, 1]) : 0;
  const cards = visible.filter(s => s.kind === "hook" || s.kind === "findings" || s.kind === "end");
  const app = visible.filter(s => !(s.kind === "hook" || s.kind === "findings" || s.kind === "end"));
  return (
    <AbsoluteFill style={{ background: LOOK.canvas }}>
      <Window chapter={ch ? ch.label : ""} chapterK={chK}>
        {app.map(s => {
          const op = s.fadeIn ? lerp(t, [s.start - s.fadeIn, s.start], [0, 1], Easing.linear) : 1;
          return <div key={s.id} style={{ position: "absolute", inset: 0, opacity: op }}><AppContent sh={s} t={t} /><Chip sh={s} t={t} /></div>;
        })}
      </Window>
      {tl.wipes.map((w, i) => <LimeWipe key={i} t={t} at={w} />)}
      {cards.map(s => {
        const op = s.fadeIn ? lerp(t, [s.start - s.fadeIn, s.start], [0, 1], Easing.linear) : 1;
        const P = (s.kind === "hook" ? HookCard : s.kind === "findings" ? FindingsCard : EndCard) as React.FC<any>;
        return <div key={s.id} style={{ position: "absolute", inset: 0, opacity: op }}><P t={t - s.start} dur={s.end - s.start} {...(s.props || {})} /></div>;
      })}
      {!visible.some(s => s.kind === "hook") && <Captions tl={tl} t={t} />}
    </AbsoluteFill>
  );
};
