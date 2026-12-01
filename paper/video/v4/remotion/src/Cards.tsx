import React from "react";
import { AbsoluteFill, Img, interpolate, interpolateColors, Easing } from "remotion";
import { C, F, WIN, ASSET, CANVAS, BEZEL } from "./theme";

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const ease = Easing.bezier(0.65, 0, 0.35, 1);
const easeOut = Easing.bezier(0.16, 1, 0.3, 1);
const L = (t: number, a: number[], b: number[], e = easeOut) => interpolate(t, a, b, { ...clamp, easing: e });

// Words rise in one at a time (kinetic beat, 60 ms stagger).
const Rise: React.FC<{ text: string; t: number; at: number; style: React.CSSProperties; stagger?: number }> = ({ text, t, at, style, stagger = 0.06 }) => (
  <div style={style}>
    {text.split(" ").map((w, i) => {
      const k = L(t, [at + i * stagger, at + i * stagger + 0.5], [0, 1]);
      return <span key={i} style={{ display: "inline-block", opacity: k, transform: `translateY(${(1 - k) * 24}px)`, marginRight: "0.26em" }}>{w}</span>;
    })}
  </div>
);

const Eyebrow: React.FC<{ children: React.ReactNode; style?: React.CSSProperties }> = ({ children, style }) => (
  <div style={{ fontFamily: F.sans, fontWeight: 600, fontSize: 20, letterSpacing: 3, textTransform: "uppercase", color: C.lime, ...style }}>{children}</div>
);

// ---- Hook: the live report in perspective, dimmed, with the hook words; it lands flat into the window at `land`.
export const HookCard: React.FC<{ t: number; dur: number; img: string; lines: { text: string; at: number }[]; land: number }> = ({ t, dur, img, lines, land }) => {
  const k = L(t, [land, land + 1.1], [0, 1], ease);           // 0 = tilted, 1 = flat in the window
  const drift = L(t, [0, land], [0, 1], Easing.linear);       // slow drift before landing
  const textOut = L(t, [land - 0.35, land + 0.1], [1, 0], ease);
  const rx = 24 * (1 - k) - 2 * drift * (1 - k), rz = -7 * (1 - k), sc = 1.18 - 0.18 * k + 0.03 * drift * (1 - k);
  const dim = 0.8 * (1 - k);
  const cx = WIN.x + WIN.w / 2, cy = WIN.y + (WIN.bar + WIN.h) / 2;
  const fade = L(t, [0, 0.6], [0, 1]);
  return (
    <AbsoluteFill style={{ background: interpolateColors(k, [0, 1], [C.page, CANVAS]), opacity: fade }}>
      <div style={{ position: "absolute", left: 0, top: 0, width: 1920, height: 1080, perspective: 2200, perspectiveOrigin: `${cx}px ${cy - 200}px` }}>
        <div style={{ position: "absolute", left: WIN.x - BEZEL, top: WIN.y, width: WIN.w + 2 * BEZEL, height: WIN.bar + WIN.h + BEZEL, borderRadius: WIN.r, overflow: "hidden", background: C.charcoal,
          transform: `translateY(${(1 - k) * 60}px) rotateX(${rx}deg) rotateZ(${rz}deg) scale(${sc})`, transformOrigin: "50% 40%" }}>
          <div style={{ height: WIN.bar, display: "flex", alignItems: "center", justifyContent: "center" }}>
            <div style={{ fontFamily: F.mono, fontSize: 16, color: "#C9D2C4", background: C.charcoalRaised, borderRadius: 6, padding: "3px 18px" }}><span style={{ color: "#8E988C" }}>https://</span>vistadex-app.pages.dev</div>
          </div>
          <Img src={ASSET + img} style={{ width: WIN.w, height: WIN.h, display: "block", marginLeft: BEZEL, borderRadius: 10 }} />
          <div style={{ position: "absolute", inset: 0, background: C.page, opacity: dim }} />
        </div>
      </div>
      <div style={{ position: "absolute", left: 0, right: 0, top: 330, textAlign: "center", opacity: textOut }}>
        {lines.map((l, i) => (
          <Rise key={i} text={l.text} t={t} at={l.at}
            style={{ fontFamily: F.serif, fontWeight: 400, fontSize: i === 0 ? 92 : 84, lineHeight: 1.12, color: i === lines.length - 1 ? C.lime : C.onPage, letterSpacing: -1.5, marginBottom: 18 }} />
        ))}
      </div>
    </AbsoluteFill>
  );
};

// ---- Findings: count-ups and a 10-figure row.
const Person: React.FC<{ filled: boolean; k: number }> = ({ filled, k }) => (
  <svg width={48} height={72} viewBox="0 0 32 48" style={{ opacity: 0.25 + 0.75 * k }}>
    <circle cx={16} cy={9} r={7} fill={filled ? C.lime : "none"} stroke={filled ? C.lime : C.onPageMuted} strokeWidth={2} />
    <path d="M3 46V30c0-7 6-12 13-12s13 5 13 12v16Z" fill={filled ? C.lime : "none"} stroke={filled ? C.lime : C.onPageMuted} strokeWidth={2} strokeLinejoin="round" />
  </svg>
);
export const FindingsCard: React.FC<{ t: number; dur: number; tA: number; tB: number; tC: number }> = ({ t, dur, tA, tB, tC }) => {
  const out = L(t, [dur - 0.4, dur], [1, 0], ease);
  const cnt = (to: number, at: number) => Math.round(L(t, [at, at + 1.2], [0, to], Easing.out(Easing.cubic)));
  const stat = (k: number) => ({ opacity: k, transform: `translateY(${(1 - k) * 20}px)` });
  const big = { fontFamily: F.serif, fontSize: 132, lineHeight: 1, color: C.onPage, letterSpacing: -3 } as const;
  const small = { fontFamily: F.sans, fontSize: 28, color: C.onPageMuted, marginTop: 10 } as const;
  return (
    <AbsoluteFill style={{ background: C.page, opacity: out }}>
      <div style={{ position: "absolute", left: 160, top: 110, right: 160 }}>
        <Eyebrow style={{ opacity: L(t, [0, 0.5], [0, 1]) }}>What our study found</Eyebrow>
        <div style={{ display: "flex", gap: 110, marginTop: 36 }}>
          <div style={stat(L(t, [tA, tA + 0.5], [0, 1]))}><div style={big}>{cnt(30, tA)}</div><div style={small}>study participants</div></div>
          <div style={stat(L(t, [tA + 0.4, tA + 0.9], [0, 1]))}><div style={big}>{cnt(67, tA + 0.4)}</div><div style={small}>live reports run on the site</div></div>
          <div style={stat(L(t, [tA + 0.8, tA + 1.3], [0, 1]))}><div style={big}>{cnt(1017, tA + 0.8).toLocaleString("en-US")}</div><div style={small}>dead startups in the graveyard</div></div>
        </div>
        <div style={{ marginTop: 64, ...stat(L(t, [tB, tB + 0.5], [0, 1])) }}>
          <div style={{ display: "flex", gap: 12, alignItems: "flex-end" }}>
            {Array.from({ length: 20 }).map((_, i) => <Person key={i} filled={i < 18} k={L(t, [tB + 0.2 + i * 0.05, tB + 0.5 + i * 0.05], [0, 1])} />)}
            <div style={{ fontFamily: F.serif, fontSize: 92, lineHeight: 1, color: C.lime, marginLeft: 32, letterSpacing: -2 }}>18 of 20</div>
          </div>
          <div style={{ fontFamily: F.sans, fontSize: 34, lineHeight: 1.35, color: C.onPage, marginTop: 24, maxWidth: 1400 }}>
            who compared both tools said VistaDex was more honest about what it didn't know than their usual chatbot.
          </div>
          <div style={{ fontFamily: F.sans, fontSize: 30, color: C.onPageMuted, marginTop: 18, ...stat(L(t, [tC, tC + 0.5], [0, 1])) }}>
            <span style={{ fontFamily: F.serif, fontSize: 44, color: C.lime, marginRight: 14 }}>3 in 4</span>found it more accurate.
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

// ---- End card: wordmark, tagline, URL and a QR code to the live site.
export const EndCard: React.FC<{ t: number; dur: number; qr: string; tag: string }> = ({ t, dur, qr, tag }) => {
  const a = L(t, [0.1, 0.8], [0, 1]), b = L(t, [0.5, 1.2], [0, 1]), c = L(t, [0.9, 1.6], [0, 1]);
  const out = L(t, [dur - 0.6, dur], [1, 0], ease);
  return (
    <AbsoluteFill style={{ background: C.page, opacity: out }}>
      <div style={{ position: "absolute", left: 220, top: 260, opacity: a, transform: `translateY(${(1 - a) * 20}px)`, display: "flex", alignItems: "center", gap: 28 }}>
        <div style={{ width: 112, height: 112, borderRadius: 26, background: C.lime, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: F.serif, fontWeight: 600, fontSize: 76, color: C.onLime }}>V</div>
        <div style={{ fontFamily: F.serif, fontSize: 128, color: C.onPage, letterSpacing: -3 }}>VistaDex</div>
      </div>
      <div style={{ position: "absolute", left: 220, top: 430, width: 1000, opacity: b, fontFamily: F.serif, fontSize: 62, lineHeight: 1.15, color: C.lime, letterSpacing: -1 }}>{tag}</div>
      <div style={{ position: "absolute", left: 220, top: 700, opacity: c, fontFamily: F.mono, fontSize: 38, color: C.onPage }}>vistadex-app.pages.dev</div>
      <div style={{ position: "absolute", right: 220, top: 290, opacity: c, background: C.card, borderRadius: 20, padding: 26 }}>
        <div dangerouslySetInnerHTML={{ __html: qr }} style={{ width: 300, height: 300 }} />
        <div style={{ fontFamily: F.sans, fontSize: 22, color: C.ink, textAlign: "center", marginTop: 12 }}>Scan to try it</div>
      </div>
    </AbsoluteFill>
  );
};
