/* 설교 숏츠 스튜디오 v4 — Canvas WYSIWYG Dark Studio Engine */

const CONTENT_KEYS = [
  "badgeText", "mainTitle", "footerText", "clipStart", "clipEnd",
  "metaDate", "metaScripture", "metaSermonTitle", "metaChurchPastor",
];

// 8 Built-in Style Presets (zero church names inside preset labels)
const STYLE_PRESETS = {
  splitCleanHeader: {
    activePreset: "splitCleanHeader",
    layout: "split",
    splitTopPct: 19,
    splitBottomPct: 17,
    splitTopColor: "#efece6",
    splitBottomColor: "#2e4a72",
    splitTextureOn: true,
    splitDividerOn: true,
    blurStrength: 24,
    videoZoom: 100,
    videoPanX: 0,
    videoPanY: 0,
    videoBrightness: 0.0,
    videoContrast: 1.03,
    videoSaturation: 1.02,
    vignetteOn: false,
    vignetteColor: "#141820",
    vigTop: 55,
    vigBottom: 60,
    frameOn: false,
    frameColor: "#ffffff",
    frameAlpha: 40,
    badgeOn: true,
    badgeStyle: "rect",
    badgeAlign: "left",
    badgeBg: "#f3c84b",
    badgeColor: "#1e2430",
    badgeSize: 34,
    badgeRadius: 6,
    badgeX: 60,
    badgeY: 262,
    titleOn: true,
    titleFont: "GmarketSans",
    titleWeight: "700",
    titleSize: 88,
    lineHeight: 1.12,
    letterSpacing: -2,
    titleAlign: "center",
    titleColor: "#4a7ec7",
    accentColor: "#e89238",
    hlColor: "#f3c84b",
    titleStrokeOn: true,
    titleStrokeW: 7,
    titleStrokeColor: "#ffffff",
    titleShadowOn: true,
    titleShadowBlur: 12,
    titleShadowAlpha: 42,
    titleGlowOn: false,
    titleGlowColor: "#facc15",
    titleGlowBlur: 18,
    strikeWidth: 5,
    titleY: 112,
    capOn: true,
    capFont: "Malgun Gothic",
    capSize: 48,
    capMaxChars: 18,
    capColor: "#ffffff",
    capStrokeColor: "#121212",
    capStrokeW: 0,
    capShadow: 0,
    capBold: true,
    capItalic: false,
    subBgMode: "box",
    capBoxColor: "#1f2227",
    capBoxAlpha: 78,
    subBandH: 180,
    capY: 1518,
    footerOn: true,
    footerSize: 30,
    footerColor: "#e6edf7",
    footerY: 1682,
  },
  coralBadge: {
    activePreset: "coralBadge",
    layout: "crop",
    vignetteOn: true, vignetteColor: "#181310", vigTop: 72, vigBottom: 74,
    frameOn: false, frameColor: "#ffffff", frameAlpha: 38,
    videoZoom: 100, videoPanX: 0, videoPanY: 0, videoBrightness: -0.04, videoContrast: 1.04, videoSaturation: 1.0,
    badgeOn: true, badgeStyle: "pill", badgeAlign: "center", badgeBg: "#d95d48", badgeColor: "#ffffff", badgeSize: 38, badgeRadius: 10, badgeX: 540, badgeY: 240,
    titleOn: true, titleFont: "Paperlogy", titleWeight: "800", titleSize: 100, lineHeight: 1.15, letterSpacing: -2, titleAlign: "center",
    titleColor: "#f2efe9", accentColor: "#f8b4a6", hlColor: "#d95d48",
    titleStrokeOn: false, titleStrokeW: 5, titleStrokeColor: "#141414", titleShadowOn: true, titleShadowBlur: 18, titleShadowAlpha: 68, titleGlowOn: false,
    titleY: 325,
    capOn: true, capFont: "Malgun Gothic", capSize: 54, capMaxChars: 17, capColor: "#ffffff", capStrokeColor: "#101010", capStrokeW: 4, capShadow: 2, capBold: true, capItalic: false,
    subBgMode: "none", capBoxColor: "#000000", capBoxAlpha: 68, subBandH: 210, capY: 1450,
    footerOn: true, footerSize: 30, footerColor: "#e2ded8", footerY: 1720,
  },
  roseEditorial: {
    activePreset: "roseEditorial",
    layout: "crop",
    vignetteOn: true, vignetteColor: "#1c1216", vigTop: 70, vigBottom: 76,
    frameOn: true, frameColor: "#f2b8c6", frameAlpha: 42,
    videoZoom: 104, videoPanX: 0, videoPanY: 0, videoBrightness: -0.04, videoContrast: 1.05, videoSaturation: 0.96,
    badgeOn: true, badgeStyle: "pill", badgeAlign: "center", badgeBg: "#a35568", badgeColor: "#ffffff", badgeSize: 34, badgeRadius: 12, badgeX: 540, badgeY: 245,
    titleOn: true, titleFont: "Paperlogy", titleWeight: "800", titleSize: 96, lineHeight: 1.16, letterSpacing: -2, titleAlign: "center",
    titleColor: "#ffffff", accentColor: "#f5b6c5", hlColor: "#a35568",
    titleStrokeOn: false, titleStrokeW: 5, titleStrokeColor: "#1a0f12", titleShadowOn: true, titleShadowBlur: 18, titleShadowAlpha: 65, titleGlowOn: false,
    titleY: 328,
    capOn: true, capFont: "Pretendard", capSize: 52, capMaxChars: 17, capColor: "#ffffff", capStrokeColor: "#1c1216", capStrokeW: 4, capShadow: 2, capBold: true, capItalic: false,
    subBgMode: "none", capBoxColor: "#1c1216", capBoxAlpha: 72, subBandH: 210, capY: 1445,
    footerOn: true, footerSize: 30, footerColor: "#f0d6dd", footerY: 1722,
  },
  forestSerif: {
    activePreset: "forestSerif",
    layout: "crop",
    vignetteOn: true, vignetteColor: "#111710", vigTop: 74, vigBottom: 78,
    frameOn: false, frameColor: "#dce2d4", frameAlpha: 38,
    videoZoom: 100, videoPanX: 0, videoPanY: 0, videoBrightness: -0.06, videoContrast: 1.02, videoSaturation: 0.92,
    badgeOn: true, badgeStyle: "pill", badgeAlign: "center", badgeBg: "#2e3d28", badgeColor: "#eef0be", badgeSize: 34, badgeRadius: 8, badgeX: 540, badgeY: 250,
    titleOn: true, titleFont: "Noto Serif KR", titleWeight: "700", titleSize: 94, lineHeight: 1.22, letterSpacing: -1, titleAlign: "center",
    titleColor: "#e6eadf", accentColor: "#eef0be", hlColor: "#4d6142",
    titleStrokeOn: false, titleStrokeW: 4, titleStrokeColor: "#0e120c", titleShadowOn: true, titleShadowBlur: 18, titleShadowAlpha: 72, titleGlowOn: false,
    titleY: 335,
    capOn: true, capFont: "Noto Serif KR", capSize: 50, capMaxChars: 17, capColor: "#f4f6ee", capStrokeColor: "#0e120c", capStrokeW: 3, capShadow: 2, capBold: true, capItalic: false,
    subBgMode: "box", capBoxColor: "#192418", capBoxAlpha: 74, subBandH: 210, capY: 1445,
    footerOn: true, footerSize: 30, footerColor: "#cbd1bf", footerY: 1720,
  },
  navyClassic: {
    activePreset: "navyClassic",
    layout: "crop",
    vignetteOn: true, vignetteColor: "#101e3a", vigTop: 78, vigBottom: 76,
    frameOn: true, frameColor: "#f6d28b", frameAlpha: 35,
    videoZoom: 100, videoPanX: 0, videoPanY: 0, videoBrightness: -0.05, videoContrast: 1.04, videoSaturation: 1.0,
    badgeOn: true, badgeStyle: "pill", badgeAlign: "center", badgeBg: "#1f3563", badgeColor: "#f6d28b", badgeSize: 34, badgeRadius: 8, badgeX: 540, badgeY: 242,
    titleOn: true, titleFont: "Pretendard", titleWeight: "800", titleSize: 94, lineHeight: 1.16, letterSpacing: -2, titleAlign: "center",
    titleColor: "#ffffff", accentColor: "#f6d28b", hlColor: "#2563eb",
    titleStrokeOn: false, titleStrokeW: 5, titleStrokeColor: "#0c1529", titleShadowOn: true, titleShadowBlur: 16, titleShadowAlpha: 68, titleGlowOn: false,
    titleY: 325,
    capOn: true, capFont: "Malgun Gothic", capSize: 52, capMaxChars: 17, capColor: "#ffffff", capStrokeColor: "#0c1529", capStrokeW: 0, capShadow: 0, capBold: true, capItalic: false,
    subBgMode: "band", capBoxColor: "#142648", capBoxAlpha: 82, subBandH: 210, capY: 1455,
    footerOn: true, footerSize: 30, footerColor: "#dbeafe", footerY: 1725,
  },
  yellowImpact: {
    activePreset: "yellowImpact",
    layout: "crop",
    vignetteOn: true, vignetteColor: "#0a0a0a", vigTop: 70, vigBottom: 74,
    frameOn: false, frameColor: "#facc15", frameAlpha: 45,
    videoZoom: 106, videoPanX: 0, videoPanY: 0, videoBrightness: -0.05, videoContrast: 1.08, videoSaturation: 1.05,
    badgeOn: true, badgeStyle: "rect", badgeAlign: "center", badgeBg: "#facc15", badgeColor: "#111827", badgeSize: 36, badgeRadius: 4, badgeX: 540, badgeY: 235,
    titleOn: true, titleFont: "Black Han Sans", titleWeight: "900", titleSize: 108, lineHeight: 1.10, letterSpacing: -2, titleAlign: "center",
    titleColor: "#ffffff", accentColor: "#facc15", hlColor: "#facc15",
    titleStrokeOn: true, titleStrokeW: 9, titleStrokeColor: "#0f172a", titleShadowOn: true, titleShadowBlur: 16, titleShadowAlpha: 72, titleGlowOn: false,
    titleY: 320,
    capOn: true, capFont: "Malgun Gothic", capSize: 56, capMaxChars: 15, capColor: "#ffe047", capStrokeColor: "#000000", capStrokeW: 5, capShadow: 2.5, capBold: true, capItalic: false,
    subBgMode: "none", capBoxColor: "#000000", capBoxAlpha: 72, subBandH: 220, capY: 1445,
    footerOn: true, footerSize: 30, footerColor: "#e5e7eb", footerY: 1720,
  },
  blurCinema: {
    activePreset: "blurCinema",
    layout: "blur",
    blurStrength: 24,
    vignetteOn: true, vignetteColor: "#090c12", vigTop: 65, vigBottom: 68,
    frameOn: false, frameColor: "#93c5fd", frameAlpha: 30,
    videoZoom: 100, videoPanX: 0, videoPanY: 0, videoBrightness: -0.01, videoContrast: 1.04, videoSaturation: 1.02,
    badgeOn: true, badgeStyle: "pill", badgeAlign: "center", badgeBg: "#ffffff", badgeColor: "#111827", badgeSize: 34, badgeRadius: 12, badgeX: 540, badgeY: 270,
    titleOn: true, titleFont: "SUITE", titleWeight: "900", titleSize: 94, lineHeight: 1.16, letterSpacing: -2, titleAlign: "center",
    titleColor: "#ffffff", accentColor: "#93c5fd", hlColor: "#2563eb",
    titleStrokeOn: false, titleStrokeW: 5, titleStrokeColor: "#000000", titleShadowOn: true, titleShadowBlur: 18, titleShadowAlpha: 65, titleGlowOn: false,
    titleY: 360,
    capOn: true, capFont: "Malgun Gothic", capSize: 52, capMaxChars: 18, capColor: "#ffffff", capStrokeColor: "#000000", capStrokeW: 0, capShadow: 0, capBold: true, capItalic: false,
    subBgMode: "box", capBoxColor: "#0f172a", capBoxAlpha: 76, subBandH: 200, capY: 1445,
    footerOn: true, footerSize: 30, footerColor: "#cbd5e1", footerY: 1725,
  },
  minimalBroadcast: {
    activePreset: "minimalBroadcast",
    layout: "crop",
    vignetteOn: true, vignetteColor: "#0f1115", vigTop: 62, vigBottom: 68,
    frameOn: false, frameColor: "#ffffff", frameAlpha: 30,
    videoZoom: 100, videoPanX: 0, videoPanY: 0, videoBrightness: -0.02, videoContrast: 1.04, videoSaturation: 0.98,
    badgeOn: true, badgeStyle: "rect", badgeAlign: "center", badgeBg: "#c82e2e", badgeColor: "#ffffff", badgeSize: 32, badgeRadius: 4, badgeX: 540, badgeY: 235,
    titleOn: true, titleFont: "Pretendard", titleWeight: "900", titleSize: 92, lineHeight: 1.16, letterSpacing: -3, titleAlign: "center",
    titleColor: "#ffffff", accentColor: "#fca5a5", hlColor: "#c82e2e",
    titleStrokeOn: false, titleStrokeW: 4, titleStrokeColor: "#000000", titleShadowOn: true, titleShadowBlur: 14, titleShadowAlpha: 60, titleGlowOn: false,
    titleY: 315,
    capOn: true, capFont: "Pretendard", capSize: 50, capMaxChars: 18, capColor: "#ffffff", capStrokeColor: "#000000", capStrokeW: 0, capShadow: 0, capBold: true, capItalic: false,
    subBgMode: "band", capBoxColor: "#111111", capBoxAlpha: 86, subBandH: 190, capY: 1455,
    footerOn: true, footerSize: 28, footerColor: "#e2e8f0", footerY: 1720,
  },
};

const DEFAULT_STATE = {
  ...STYLE_PRESETS.splitCleanHeader,
  badgeText: "누가복음 1:46-50",
  mainTitle: "대대에 {c}이르는도다!{/c}",
  footerText: "2026.12.20 주일예배 말씀 · 은혜교회",
  clipStart: 0,
  clipEnd: 60,
  logoOn: false,
  logoFile: "",
  logoX: 490,
  logoY: 1658,
  logoSize: 70,
  logoOpacity: 92,
  bgmFile: "",
  bgmVolume: 12,
  bgmDucking: false,
  voiceLoudnorm: true,
  bgmFadeIn: 1.2,
  fadeOut: true,
  fadeOutSec: 1.2,
  outroEnabled: false,
  outroStyle: "gradient",
  outroTransition: "crossfade",
  outroDuration: 2.5,
  outroBgColor: "#1e2d44",
  outroBgColor2: "#0f172a",
  outroAccentColor: "#f3c84b",
  outroDividerOn: true,
  outroTextColor: "#ffffff",
  outroTextHlColor: "#f3c84b",
  outroText: "함께 예배드립니다\n{c}주님의 이름으로 축복합니다{/c}",
  outroUseLogo: true,
  outroLogoX: 540,
  outroLogoY: 760,
  outroLogoSize: 260,
  outroLogoOpacity: 100,
  outroTextFont: "Pretendard",
  outroTextWeight: "700",
  outroTextSize: 56,
  outroTextLineHeight: 1.35,
  outroTextLetterSpacing: 0,
  outroTextAlign: "center",
  outroTextX: 540,
  outroTextY: 1090,
  outroTextStrokeOn: false,
  outroTextStrokeW: 4,
  outroTextStrokeColor: "#0f172a",
  outroTextShadowOn: true,
  outroTextGlowOn: false,
  outroTextGlowColor: "#facc15",
  thumbCleanNoSub: true,
  safeZoneOn: true,
  dragGuideOn: true,
  snapGuideOn: true,
};

const STORAGE_DRAFT_KEY = "sermonShortsV4_draft";
const STORAGE_PRESETS_KEY = "sermonShortsV4_myPresets";

let state = loadDraftState();
let currentJob = null;
let currentSubs = [
  { start: 0, end: 4.5, text: "실제 설교 음성이 그대로 자막으로 표시됩니다." },
  { start: 4.5, end: 9.0, text: "3단 분할 클린 헤더 프리셋이 기본 적용되었습니다." },
];
let activeSubIdx = 0;
let bgmTracks = [];
let logoFiles = [];
let logoImg = null;
let thumbTimeSec = null;
let sourceMode = "youtube";
let isPlayingPreview = false;
let isAuditioningBgm = false;
let showingOutroPreview = false;
let latestUpdateInfo = null;

// Drag & Snap State
let hitBoxes = [];
let hoveredBox = null;
let draggingBox = null;
let selectedTargetId = "title";
let dragStartMouse = { x: 0, y: 0 };
let dragStartVal = { x: 0, y: 0 };
let snapGuides = { vx: false, hy: false, targetX: 540, targetY: 960, yLabel: "상하 중앙" };
let nudgeStep = 4;

// History (Ctrl+Z / Ctrl+Y)
const MAX_HISTORY = 70;
let historyStack = [];
let historyIndex = -1;
let historyTimer = null;

// Procedural subtle paper/stone grain texture for split header
let stonePatternCanvas = null;

const canvas = document.getElementById("overlayCanvas");
const ctx = canvas.getContext("2d");
const videoEl = document.getElementById("previewVideo");
const videoBgEl = document.getElementById("previewVideoBg");
const bgmAudio = document.getElementById("bgmAudio");

// ---------- Security & Utilities ----------
function escapeHtml(str) {
  return String(str ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

function fmtTime(sec) {
  const s = Math.max(0, Number(sec) || 0);
  return `${String(Math.floor(s / 60)).padStart(2, "0")}:${String(Math.floor(s % 60)).padStart(2, "0")}`;
}

function fmtEta(sec) {
  if (sec === null || sec === undefined || isNaN(sec)) return "남은 시간 계산 중...";
  if (sec <= 0) return "거의 완료!";
  if (sec < 60) return `약 ${sec}초 남음`;
  return `약 ${Math.floor(sec / 60)}분 ${sec % 60}초 남음`;
}

function makeTaskId(prefix) {
  return `${prefix}_${Date.now()}_${Math.random().toString(36).slice(2, 8)}`;
}

function showToast(msg, isErr = false) {
  const t = document.getElementById("toast");
  t.textContent = msg;
  t.style.background = isErr ? "#dc2626" : "#10b981";
  t.classList.add("show");
  clearTimeout(showToast._tm);
  showToast._tm = setTimeout(() => t.classList.remove("show"), 2600);
}

function hexToRgba(hex, opacityPct) {
  const c = (hex || "#000000").replace("#", "");
  const full = c.length === 3 ? c.split("").map((x) => x + x).join("") : c.padEnd(6, "0").slice(0, 6);
  const r = parseInt(full.slice(0, 2), 16) || 0;
  const g = parseInt(full.slice(2, 4), 16) || 0;
  const b = parseInt(full.slice(4, 6), 16) || 0;
  const a = Math.max(0, Math.min(1, Number(opacityPct) / 100));
  return `rgba(${r}, ${g}, ${b}, ${a.toFixed(2)})`;
}

function isLightColor(hex) {
  const c = (hex || "#000000").replace("#", "");
  const full = c.length === 3 ? c.split("").map((x) => x + x).join("") : c.padEnd(6, "0").slice(0, 6);
  const lum = parseInt(full.slice(0, 2), 16) * 299 + parseInt(full.slice(2, 4), 16) * 587 + parseInt(full.slice(4, 6), 16) * 114;
  return lum > 145000;
}

function roundRect(c, x, y, w, h, r) {
  const rad = Math.min(Math.max(0, r), w / 2, h / 2);
  c.beginPath();
  c.moveTo(x + rad, y);
  c.arcTo(x + w, y, x + w, y + h, rad);
  c.arcTo(x + w, y + h, x, y + h, rad);
  c.arcTo(x, y + h, x, y, rad);
  c.arcTo(x, y, x + w, y, rad);
  c.closePath();
}

function getStoneTextureCanvas() {
  if (stonePatternCanvas) return stonePatternCanvas;
  const pc = document.createElement("canvas");
  pc.width = 240;
  pc.height = 240;
  const pctx = pc.getContext("2d");
  // Subtle seeded marble/paper grain
  let seed = 42;
  const rnd = () => {
    seed = (seed * 1664525 + 1013904223) % 4294967296;
    return seed / 4294967296;
  };
  for (let i = 0; i < 2400; i++) {
    const x = rnd() * 240;
    const y = rnd() * 240;
    const r = 0.5 + rnd() * 2.2;
    const light = rnd() > 0.5;
    pctx.fillStyle = light ? `rgba(255,255,255,${(rnd() * 0.09).toFixed(3)})` : `rgba(80,74,64,${(rnd() * 0.045).toFixed(3)})`;
    pctx.fillRect(x, y, r, r);
  }
  // Soft diagonal wisps
  pctx.strokeStyle = "rgba(120,115,105,0.035)";
  pctx.lineWidth = 14;
  for (let i = 0; i < 5; i++) {
    pctx.beginPath();
    pctx.moveTo(rnd() * 240, 0);
    pctx.bezierCurveTo(rnd() * 240, 80, rnd() * 240, 160, rnd() * 240, 240);
    pctx.stroke();
  }
  stonePatternCanvas = pc;
  return pc;
}

// ---------- Persistence & History ----------
function loadDraftState() {
  try {
    const raw = localStorage.getItem(STORAGE_DRAFT_KEY);
    if (!raw) return { ...DEFAULT_STATE };
    return { ...DEFAULT_STATE, ...JSON.parse(raw) };
  } catch {
    return { ...DEFAULT_STATE };
  }
}

function saveDraftState() {
  try { localStorage.setItem(STORAGE_DRAFT_KEY, JSON.stringify(state)); } catch {}
}

function listMyPresets() {
  try { return JSON.parse(localStorage.getItem(STORAGE_PRESETS_KEY) || "[]"); } catch { return []; }
}

function captureSnap() {
  return { stateJson: JSON.stringify(state), subsJson: JSON.stringify(currentSubs) };
}

function snapsEqual(a, b) {
  return a && b && a.stateJson === b.stateJson && a.subsJson === b.subsJson;
}

function updateHistoryUI() {
  const pending = historyIndex >= 0 && !snapsEqual(captureSnap(), historyStack[historyIndex]);
  document.getElementById("undoBtn").disabled = !(historyIndex > 0 || pending);
  document.getElementById("redoBtn").disabled = !(historyIndex < historyStack.length - 1);
  document.getElementById("historyBadge").textContent = `${historyIndex + 1}/${historyStack.length}`;
}

function commitHistory() {
  if (historyTimer) { clearTimeout(historyTimer); historyTimer = null; }
  const snap = captureSnap();
  if (historyIndex >= 0 && snapsEqual(snap, historyStack[historyIndex])) { updateHistoryUI(); return; }
  if (historyIndex < historyStack.length - 1) historyStack = historyStack.slice(0, historyIndex + 1);
  historyStack.push(snap);
  if (historyStack.length > MAX_HISTORY) historyStack.shift();
  historyIndex = historyStack.length - 1;
  updateHistoryUI();
}

function scheduleHistory(delay = 360) {
  if (historyTimer) clearTimeout(historyTimer);
  updateHistoryUI();
  historyTimer = setTimeout(() => { historyTimer = null; commitHistory(); }, delay);
}

function restoreSnap(snap) {
  if (!snap) return;
  state = { ...DEFAULT_STATE, ...JSON.parse(snap.stateJson) };
  currentSubs = JSON.parse(snap.subsJson);
  syncInputsFromState();
  renderSubEditor();
  applyVideoStyle();
  loadLogoImageFromState();
  loadFontsAndRender();
  saveDraftState();
  updateHistoryUI();
}

function undo() {
  if (historyTimer) {
    clearTimeout(historyTimer); historyTimer = null;
    const cur = captureSnap();
    if (historyIndex >= 0 && !snapsEqual(cur, historyStack[historyIndex])) {
      historyStack = historyStack.slice(0, historyIndex + 1);
      historyStack.push(cur);
      historyIndex = historyStack.length - 1;
    }
  }
  if (historyIndex <= 0) return showToast("더 이상 되돌릴 작업이 없습니다.");
  historyIndex--;
  restoreSnap(historyStack[historyIndex]);
}

function redo() {
  if (historyTimer) { clearTimeout(historyTimer); historyTimer = null; }
  if (historyIndex >= historyStack.length - 1) return showToast("다시 실행할 작업이 없습니다.");
  historyIndex++;
  restoreSnap(historyStack[historyIndex]);
}

// ---------- Rich Text Parser (Title) ----------
function getTitleFontStr(sizePx) {
  return `${state.titleWeight || "800"} ${sizePx}px "${state.titleFont || "Pretendard"}", "Noto Sans KR", "Malgun Gothic", sans-serif`;
}

function measureTextSp(c, text, sp) {
  const chars = Array.from(text || "");
  let w = 0;
  for (let i = 0; i < chars.length; i++) w += c.measureText(chars[i]).width + (i < chars.length - 1 ? sp : 0);
  return w;
}

function drawTextSp(c, text, x, y, sp, mode = "fill") {
  const chars = Array.from(text || "");
  let cx = x;
  for (let i = 0; i < chars.length; i++) {
    if (mode === "stroke") c.strokeText(chars[i], cx, y);
    else c.fillText(chars[i], cx, y);
    cx += c.measureText(chars[i]).width + sp;
  }
}

function parseRichLine(lineStr, defaultColor, accentColor = state.accentColor) {
  const tokens = [];
  const reg = /(\{c\}|\{\/c\}|\{#[0-9a-fA-F]{3,6}\}|\{\/\}|\{big\}|\{\/big\}|\{sm\}|\{\/sm\}|\{hl\}|\{\/hl\}|\{box\}|\{\/box\}|\{s\}|\{\/s\}|\{ds\}|\{\/ds\})/g;
  const colSt = [defaultColor];
  const scSt = [1];
  let hl = 0, box = 0, s = 0, ds = 0;
  for (const p of (lineStr || "").split(reg)) {
    if (!p) continue;
    if (p === "{c}") colSt.push(accentColor || defaultColor);
    else if (p === "{/c}" || p === "{/}") { if (colSt.length > 1) colSt.pop(); }
    else if (/^\{#[0-9a-fA-F]{3,6}\}$/.test(p)) colSt.push(p.slice(1, -1));
    else if (p === "{big}") scSt.push(1.22);
    else if (p === "{/big}") { if (scSt.length > 1) scSt.pop(); }
    else if (p === "{sm}") scSt.push(0.76);
    else if (p === "{/sm}") { if (scSt.length > 1) scSt.pop(); }
    else if (p === "{hl}") hl++;
    else if (p === "{/hl}") hl = Math.max(0, hl - 1);
    else if (p === "{box}") box++;
    else if (p === "{/box}") box = Math.max(0, box - 1);
    else if (p === "{s}") s++;
    else if (p === "{/s}") s = Math.max(0, s - 1);
    else if (p === "{ds}") ds++;
    else if (p === "{/ds}") ds = Math.max(0, ds - 1);
    else tokens.push({ text: p, color: colSt[colSt.length - 1], scale: scSt[scSt.length - 1], hl: hl > 0, box: box > 0, strike: s > 0, dstrike: ds > 0 });
  }
  return tokens;
}

function drawRichLine(targetCtx, lineStr, opts) {
  const W = 1080;
  const align = opts.align || "center";
  const baseSize = Number(opts.baseSize) || 88;
  const defaultColor = opts.defaultColor || "#ffffff";
  const accentColor = opts.accentColor || state.accentColor;
  const hlColor = opts.hlColor || state.hlColor || "#f3c84b";
  const fontFamily = opts.fontFamily || state.titleFont || "Pretendard";
  const fontWeight = opts.fontWeight || state.titleWeight || "800";
  const sp = Number(opts.letterSpacing) || 0;
  const tokens = parseRichLine(lineStr, defaultColor, accentColor);

  const fontStr = (sz) => `${fontWeight} ${sz}px "${fontFamily}", "Noto Sans KR", "Malgun Gothic", sans-serif`;
  let totalW = 0;
  const items = tokens.map((tk) => {
    const fSize = Math.round(baseSize * tk.scale);
    targetCtx.font = fontStr(fSize);
    const tw = measureTextSp(targetCtx, tk.text, sp);
    const padX = tk.box ? Math.round(fSize * 0.22) : 0;
    const marginX = tk.box ? Math.round(fSize * 0.08) : 0;
    const itemW = tw + padX * 2 + marginX * 2;
    totalW += itemW;
    return { ...tk, fSize, tw, padX, marginX, itemW };
  });

  const anchorX = opts.centerX !== undefined ? Number(opts.centerX) : W / 2;
  let startX = anchorX - totalW / 2;
  if (align === "left") startX = opts.centerX !== undefined ? anchorX - 380 : 60;
  else if (align === "right") startX = opts.centerX !== undefined ? anchorX + 380 - totalW : W - 60 - totalW;

  const baseY = opts.topY + baseSize * 0.86;
  let curX = startX;
  items.forEach((m) => {
    if (m.hl) {
      targetCtx.save();
      targetCtx.fillStyle = hlColor;
      targetCtx.globalAlpha = 0.88;
      const bh = Math.round(m.fSize * 0.28);
      roundRect(targetCtx, curX - 4, baseY - bh + 8, m.tw + 8, bh, 5);
      targetCtx.fill();
      targetCtx.restore();
    }
    if (m.box) {
      targetCtx.save();
      const boxBg = m.color !== defaultColor ? m.color : hlColor;
      targetCtx.fillStyle = boxBg;
      const bh = Math.round(m.fSize * 1.0);
      roundRect(targetCtx, curX + m.marginX, baseY - bh + Math.round(m.fSize * 0.14), m.tw + m.padX * 2, bh, 10);
      targetCtx.fill();
      targetCtx.restore();
    }
    curX += m.itemW;
  });

  curX = startX;
  items.forEach((m) => {
    const dx = curX + m.marginX + m.padX;
    targetCtx.font = fontStr(m.fSize);
    targetCtx.textAlign = "left";
    targetCtx.textBaseline = "alphabetic";
    const boxBg = m.color !== defaultColor ? m.color : hlColor;
    const fillCol = m.box ? (isLightColor(boxBg) ? "#0f172a" : "#ffffff") : m.color;

    if (opts.glowOn && !m.box) {
      targetCtx.save();
      targetCtx.shadowColor = opts.glowColor || "#facc15";
      targetCtx.shadowBlur = Number(opts.glowBlur) || 20;
      targetCtx.fillStyle = fillCol;
      drawTextSp(targetCtx, m.text, dx, baseY, sp, "fill");
      targetCtx.restore();
    }

    if (opts.strokeOn && !m.box) {
      targetCtx.save();
      if (opts.shadowOn) {
        targetCtx.shadowColor = hexToRgba("#000000", Number(opts.shadowAlpha) || 45);
        targetCtx.shadowBlur = Number(opts.shadowBlur) || 12;
        targetCtx.shadowOffsetY = 5;
      }
      targetCtx.strokeStyle = opts.strokeColor || "#ffffff";
      targetCtx.lineWidth = (Number(opts.strokeW) || 5) * 2;
      targetCtx.lineJoin = "round";
      targetCtx.miterLimit = 2;
      drawTextSp(targetCtx, m.text, dx, baseY, sp, "stroke");
      targetCtx.restore();
    }

    targetCtx.save();
    if (opts.shadowOn && (!opts.strokeOn || m.box)) {
      targetCtx.shadowColor = hexToRgba("#000000", Number(opts.shadowAlpha) || 55);
      targetCtx.shadowBlur = Number(opts.shadowBlur) || 14;
      targetCtx.shadowOffsetY = 5;
    }
    targetCtx.fillStyle = fillCol;
    drawTextSp(targetCtx, m.text, dx, baseY, sp, "fill");
    targetCtx.restore();

    if (m.strike || m.dstrike) {
      targetCtx.save();
      targetCtx.strokeStyle = fillCol;
      targetCtx.lineCap = "round";
      const sw = Number(opts.strikeWidth) || 5;
      const midY = baseY - m.fSize * 0.34;
      if (m.dstrike) {
        const gap = Math.max(8, m.fSize * 0.085);
        targetCtx.lineWidth = Math.max(3, sw * 0.85);
        targetCtx.beginPath();
        targetCtx.moveTo(dx - 6, midY - gap / 2); targetCtx.lineTo(dx + m.tw + 6, midY - gap / 2);
        targetCtx.moveTo(dx - 6, midY + gap / 2); targetCtx.lineTo(dx + m.tw + 6, midY + gap / 2);
        targetCtx.stroke();
      } else {
        targetCtx.lineWidth = sw;
        targetCtx.beginPath();
        targetCtx.moveTo(dx - 6, midY); targetCtx.lineTo(dx + m.tw + 6, midY);
        targetCtx.stroke();
      }
      targetCtx.restore();
    }
    curX += m.itemW;
  });

  return { left: startX, width: totalW };
}

function drawRichTitleLine(targetCtx, lineStr, align, topY, baseSize, defaultColor) {
  return drawRichLine(targetCtx, lineStr, {
    align,
    topY,
    baseSize,
    defaultColor,
    accentColor: state.accentColor,
    hlColor: state.hlColor,
    fontFamily: state.titleFont || "Pretendard",
    fontWeight: state.titleWeight || "800",
    letterSpacing: state.letterSpacing,
    strokeOn: state.titleStrokeOn,
    strokeW: state.titleStrokeW,
    strokeColor: state.titleStrokeColor,
    shadowOn: state.titleShadowOn,
    shadowBlur: state.titleShadowBlur,
    shadowAlpha: state.titleShadowAlpha,
    glowOn: state.titleGlowOn,
    glowColor: state.titleGlowColor,
    glowBlur: state.titleGlowBlur,
    strikeWidth: state.strikeWidth,
  });
}

function wrapKoreanLines(text, maxChars) {
  const clean = (text || "").trim().replace(/\r/g, "");
  if (!clean) return [];
  if (clean.includes("\n")) return clean.split("\n").filter((x) => x.trim());
  if (clean.length <= maxChars) return [clean];
  const words = clean.split(" ");
  const lines = [];
  let cur = "";
  for (const w of words) {
    const cand = cur ? `${cur} ${w}` : w;
    if (cur && cand.length > maxChars) { lines.push(cur); cur = w; }
    else cur = cand;
  }
  if (cur) lines.push(cur);
  return lines;
}

// ---------- Split Geometry Helper ----------
function getSplitMetrics() {
  const topH = Math.round(1920 * (Number(state.splitTopPct) || 19) / 100);
  const botH = Math.round(1920 * (Number(state.splitBottomPct) || 17) / 100);
  return { topH, botH, winH: 1920 - topH - botH };
}

// ---------- Canvas Overlay Renderer (Static Chrome + Dynamic Preview) ----------
function drawStaticOverlay(targetCtx, recordHits = false) {
  const W = 1080, H = 1920;
  targetCtx.clearRect(0, 0, W, H);
  if (recordHits) hitBoxes = [];

  // 0) 3-Band Split Header & Footer Bands (opaque — matches FFmpeg pad layout!)
  if (state.layout === "split") {
    const { topH, botH } = getSplitMetrics();
    // Top Header Band
    targetCtx.save();
    targetCtx.fillStyle = state.splitTopColor || "#efece6";
    targetCtx.fillRect(0, 0, W, topH);
    if (state.splitTextureOn) {
      const pat = targetCtx.createPattern(getStoneTextureCanvas(), "repeat");
      if (pat) {
        targetCtx.fillStyle = pat;
        targetCtx.fillRect(0, 0, W, topH);
      }
      // Gentle vignette warmth on top band edges
      const tGrad = targetCtx.createLinearGradient(0, 0, 0, topH);
      tGrad.addColorStop(0, "rgba(255,255,255,0.18)");
      tGrad.addColorStop(1, "rgba(180,170,155,0.16)");
      targetCtx.fillStyle = tGrad;
      targetCtx.fillRect(0, 0, W, topH);
    }
    targetCtx.restore();

    // Bottom Solid Navy/Custom Bar
    targetCtx.save();
    targetCtx.fillStyle = state.splitBottomColor || "#2e4a72";
    targetCtx.fillRect(0, H - botH, W, botH);
    targetCtx.restore();

    // Crisp subtle horizontal divider lines
    if (state.splitDividerOn) {
      targetCtx.save();
      targetCtx.fillStyle = "rgba(0,0,0,0.16)";
      targetCtx.fillRect(0, topH - 3, W, 3);
      targetCtx.fillStyle = "rgba(255,255,255,0.22)";
      targetCtx.fillRect(0, H - botH, W, 3);
      targetCtx.restore();
    }
  }

  // 1) Readability Gradient Vignette
  if (state.vignetteOn) {
    const gTop = targetCtx.createLinearGradient(0, 0, 0, H * 0.44);
    gTop.addColorStop(0, hexToRgba(state.vignetteColor, Number(state.vigTop) || 68));
    gTop.addColorStop(1, hexToRgba(state.vignetteColor, 0));
    targetCtx.fillStyle = gTop;
    targetCtx.fillRect(0, 0, W, H * 0.44);

    const gBot = targetCtx.createLinearGradient(0, H * 0.56, 0, H);
    gBot.addColorStop(0, hexToRgba(state.vignetteColor, 0));
    gBot.addColorStop(1, hexToRgba(state.vignetteColor, Number(state.vigBottom) || 72));
    targetCtx.fillStyle = gBot;
    targetCtx.fillRect(0, H * 0.56, W, H * 0.44);
  }

  // 2) Inner Frame
  if (state.frameOn) {
    targetCtx.save();
    targetCtx.strokeStyle = hexToRgba(state.frameColor, Number(state.frameAlpha) || 40);
    targetCtx.lineWidth = 3;
    targetCtx.strokeRect(36, 48, W - 72, H - 96);
    targetCtx.restore();
  }

  // 3) Church Logo
  if (state.logoOn) {
    const lh = Number(state.logoSize) || 72;
    const lw = logoImg ? Math.round((logoImg.width / Math.max(1, logoImg.height)) * lh) : lh;
    const lx = Number(state.logoX) || 490;
    const ly = Number(state.logoY) || 1660;
    if (logoImg) {
      targetCtx.save();
      targetCtx.globalAlpha = (Number(state.logoOpacity) || 92) / 100;
      targetCtx.drawImage(logoImg, lx, ly, lw, lh);
      targetCtx.restore();
    } else if (recordHits) {
      targetCtx.save();
      targetCtx.strokeStyle = "rgba(147,197,253,0.85)";
      targetCtx.fillStyle = "rgba(59,130,246,0.20)";
      targetCtx.setLineDash([6, 4]);
      targetCtx.lineWidth = 2;
      roundRect(targetCtx, lx, ly, lw, lh, 10);
      targetCtx.fill(); targetCtx.stroke(); targetCtx.setLineDash([]);
      targetCtx.fillStyle = "#bfdbfe"; targetCtx.font = '700 22px "Pretendard", sans-serif';
      targetCtx.textAlign = "center"; targetCtx.textBaseline = "middle";
      targetCtx.fillText("로고", lx + lw / 2, ly + lh / 2);
      targetCtx.restore();
    }
    if (recordHits) hitBoxes.push({ id: "logo", label: "교회 로고", x: lx, y: ly, w: lw, h: lh });
  }

  // 4) Top Badge / Scripture Pill
  if (state.badgeOn && (state.badgeText || "").trim()) {
    const bTxt = state.badgeText.trim();
    const bSize = Number(state.badgeSize) || 34;
    const by = Number(state.badgeY) || 260;
    targetCtx.save();
    targetCtx.font = `700 ${bSize}px "Pretendard", "Noto Sans KR", "Malgun Gothic", sans-serif`;
    const tw = targetCtx.measureText(bTxt).width;
    const padX = state.badgeStyle === "rect" ? 18 : 26;
    const padY = state.badgeStyle === "rect" ? 9 : 13;
    const bw = tw + padX * 2;
    const bh = bSize + padY * 2;
    let bx = (W - bw) / 2;
    if (state.badgeAlign === "left") bx = Number(state.badgeX) || 60;
    else if (state.badgeAlign === "right") bx = W - bw - 60;

    if (state.badgeStyle === "outline") {
      targetCtx.textAlign = "left"; targetCtx.textBaseline = "middle";
      targetCtx.strokeStyle = "rgba(0,0,0,0.85)"; targetCtx.lineWidth = 7; targetCtx.lineJoin = "round";
      targetCtx.strokeText(bTxt, bx + padX, by);
      targetCtx.fillStyle = state.badgeColor || "#ffffff";
      targetCtx.fillText(bTxt, bx + padX, by);
    } else {
      const rad = state.badgeStyle === "rect" ? Math.min(8, Number(state.badgeRadius) || 4) : (Number(state.badgeRadius) || 12);
      targetCtx.fillStyle = state.badgeBg || "#f3c84b";
      targetCtx.shadowColor = "rgba(0,0,0,0.22)";
      targetCtx.shadowBlur = 8;
      targetCtx.shadowOffsetY = 3;
      roundRect(targetCtx, bx, by - bh / 2, bw, bh, rad);
      targetCtx.fill();
      targetCtx.shadowColor = "transparent";
      targetCtx.fillStyle = state.badgeColor || "#1e2430";
      targetCtx.textAlign = "center"; targetCtx.textBaseline = "middle";
      targetCtx.fillText(bTxt, bx + bw / 2, by + 1);
    }
    targetCtx.restore();
    if (recordHits) hitBoxes.push({ id: "badge", label: "상단 뱃지/본문", x: bx - 6, y: by - bh / 2 - 6, w: bw + 12, h: bh + 12 });
  }

  // 5) Main Rich-Text Title
  if (state.titleOn && (state.mainTitle || "").trim()) {
    const lines = state.mainTitle.split("\n").filter((l) => l.trim() !== "");
    const baseSize = Number(state.titleSize) || 92;
    const step = baseSize * (Number(state.lineHeight) || 1.15);
    const ty = Number(state.titleY) || 110;
    let minX = Infinity, maxX = -Infinity;
    lines.forEach((line, i) => {
      const res = drawRichTitleLine(targetCtx, line, state.titleAlign || "center", ty + i * step, baseSize, state.titleColor || "#ffffff");
      minX = Math.min(minX, res.left);
      maxX = Math.max(maxX, res.left + res.width);
    });
    if (recordHits && lines.length) {
      hitBoxes.push({
        id: "title", label: "메인 타이틀",
        x: Math.max(8, minX - 18), y: ty - 10,
        w: Math.min(W - 16, maxX - minX + 36), h: lines.length * step + 16,
      });
    }
  }

  // 6) Footer Sermon Info (multi-line supported!)
  if (state.footerOn && (state.footerText || "").trim()) {
    const lines = state.footerText.split("\n").filter((l) => l.trim() !== "");
    const fSize = Number(state.footerSize) || 30;
    const lineH = fSize * 1.42;
    const fy = Number(state.footerY) || 1745;
    const startY = fy - ((lines.length - 1) * lineH) / 2;
    targetCtx.save();
    targetCtx.font = `600 ${fSize}px "Pretendard", "Noto Sans KR", "Malgun Gothic", sans-serif`;
    targetCtx.fillStyle = state.footerColor || "#e8eef7";
    targetCtx.textAlign = "center"; targetCtx.textBaseline = "middle";
    targetCtx.shadowColor = "rgba(0,0,0,0.45)"; targetCtx.shadowBlur = 8;
    let maxW = 0;
    lines.forEach((ln, i) => {
      maxW = Math.max(maxW, targetCtx.measureText(ln.trim()).width);
      targetCtx.fillText(ln.trim(), W / 2, startY + i * lineH);
    });
    targetCtx.restore();
    if (recordHits && lines.length) {
      const th = lines.length * lineH;
      hitBoxes.push({ id: "footer", label: "하단 설교 정보", x: W / 2 - maxW / 2 - 16, y: startY - lineH / 2 - 6, w: maxW + 32, h: th + 12 });
    }
  }
}

function drawCenterSnapGuides(targetCtx) {
  if (!state.snapGuideOn || !draggingBox) return;
  const W = 1080, H = 1920;
  targetCtx.save();

  // Subtle center target crosshair while dragging so user sees center immediately
  targetCtx.strokeStyle = "rgba(34, 211, 238, 0.36)";
  targetCtx.lineWidth = 2;
  targetCtx.setLineDash([]);
  targetCtx.beginPath();
  targetCtx.moveTo(W / 2 - 40, H / 2); targetCtx.lineTo(W / 2 + 40, H / 2);
  targetCtx.moveTo(W / 2, H / 2 - 40); targetCtx.lineTo(W / 2, H / 2 + 40);
  targetCtx.stroke();

  if (snapGuides.vx) {
    targetCtx.strokeStyle = "#22d3ee";
    targetCtx.setLineDash([12, 8]);
    targetCtx.lineWidth = 3;
    targetCtx.beginPath(); targetCtx.moveTo(W / 2, 0); targetCtx.lineTo(W / 2, H); targetCtx.stroke();
  }
  if (snapGuides.hy) {
    const gy = Number(snapGuides.targetY) || H / 2;
    targetCtx.strokeStyle = "#22d3ee";
    targetCtx.setLineDash([12, 8]);
    targetCtx.lineWidth = 3;
    targetCtx.beginPath(); targetCtx.moveTo(0, gy); targetCtx.lineTo(W, gy); targetCtx.stroke();
  }

  targetCtx.setLineDash([]);
  targetCtx.font = '800 22px "Pretendard", sans-serif';
  targetCtx.textAlign = "center";
  targetCtx.textBaseline = "middle";

  if (snapGuides.vx && snapGuides.hy) {
    const gy = Number(snapGuides.targetY) || H / 2;
    targetCtx.fillStyle = "rgba(6, 182, 212, 0.28)";
    targetCtx.beginPath(); targetCtx.arc(W / 2, gy, 24, 0, Math.PI * 2); targetCtx.fill();
    targetCtx.strokeStyle = "#22d3ee"; targetCtx.lineWidth = 3;
    targetCtx.beginPath(); targetCtx.arc(W / 2, gy, 12, 0, Math.PI * 2); targetCtx.stroke();
    const label = gy === H / 2 ? "정중앙 ✚" : `${snapGuides.yLabel || "영역 중앙"} · 좌우 중앙`;
    const bw = targetCtx.measureText(label).width + 30;
    targetCtx.fillStyle = "#0891b2";
    roundRect(targetCtx, W / 2 - bw / 2, Math.max(24, gy - 68), bw, 36, 999);
    targetCtx.fill();
    targetCtx.fillStyle = "#ffffff";
    targetCtx.fillText(label, W / 2, Math.max(42, gy - 50));
  } else if (snapGuides.vx) {
    const bw = 118;
    targetCtx.fillStyle = "#0891b2";
    roundRect(targetCtx, W / 2 - bw / 2, 28, bw, 34, 999);
    targetCtx.fill();
    targetCtx.fillStyle = "#ffffff";
    targetCtx.fillText("좌우 중앙", W / 2, 45);
  } else if (snapGuides.hy) {
    const gy = Number(snapGuides.targetY) || H / 2;
    const lbl = snapGuides.yLabel || "상하 중앙";
    const bw = targetCtx.measureText(lbl).width + 28;
    targetCtx.fillStyle = "#0891b2";
    roundRect(targetCtx, 28, gy - 17, bw, 34, 999);
    targetCtx.fill();
    targetCtx.fillStyle = "#ffffff";
    targetCtx.fillText(lbl, 28 + bw / 2, gy);
  }
  targetCtx.restore();
}

function drawDragHighlight(targetCtx) {
  const activeBox = draggingBox || hoveredBox;
  if (!state.dragGuideOn || !activeBox) return;
  targetCtx.save();
  targetCtx.strokeStyle = "#38bdf8";
  targetCtx.setLineDash([9, 6]);
  targetCtx.lineWidth = 3;
  targetCtx.strokeRect(activeBox.x, activeBox.y, activeBox.w, activeBox.h);
  targetCtx.setLineDash([]);
  targetCtx.font = '700 22px "Pretendard", sans-serif';
  const lw = targetCtx.measureText(activeBox.label).width + 24;
  const ly = Math.max(8, activeBox.y - 40);
  targetCtx.fillStyle = "#0284c7";
  roundRect(targetCtx, activeBox.x, ly, lw, 34, 7);
  targetCtx.fill();
  targetCtx.fillStyle = "#fff"; targetCtx.textAlign = "left"; targetCtx.textBaseline = "middle";
  targetCtx.fillText(activeBox.label, activeBox.x + 12, ly + 17);
  targetCtx.restore();
}

function drawOutroCanvas(targetCtx, recordHits = false) {
  const W = 1080, H = 1920;
  targetCtx.clearRect(0, 0, W, H);
  if (recordHits) hitBoxes = [];

  const oStyle = state.outroStyle || "solid";
  const bg1 = state.outroBgColor || "#1e2d44";
  const bg2 = state.outroBgColor2 || "#0f172a";
  const acc = state.outroAccentColor || "#f3c84b";

  // Background styles
  if (oStyle === "gradient") {
    const grad = targetCtx.createLinearGradient(0, 0, W, H);
    grad.addColorStop(0, bg1);
    grad.addColorStop(1, bg2);
    targetCtx.fillStyle = grad;
    targetCtx.fillRect(0, 0, W, H);
    const rg = targetCtx.createRadialGradient(W / 2, H * 0.42, 40, W / 2, H * 0.42, 680);
    rg.addColorStop(0, "rgba(255,255,255,0.10)");
    rg.addColorStop(1, "rgba(255,255,255,0)");
    targetCtx.fillStyle = rg;
    targetCtx.fillRect(0, 0, W, H);
  } else if (oStyle === "card") {
    targetCtx.fillStyle = bg2;
    targetCtx.fillRect(0, 0, W, H);
    targetCtx.save();
    targetCtx.fillStyle = bg1;
    targetCtx.shadowColor = "rgba(0,0,0,0.45)";
    targetCtx.shadowBlur = 40;
    roundRect(targetCtx, 88, 340, W - 176, H - 680, 42);
    targetCtx.fill();
    targetCtx.shadowColor = "transparent";
    targetCtx.strokeStyle = hexToRgba(acc, 65);
    targetCtx.lineWidth = 4;
    roundRect(targetCtx, 88, 340, W - 176, H - 680, 42);
    targetCtx.stroke();
    targetCtx.restore();
  } else if (oStyle === "splitBand") {
    targetCtx.fillStyle = bg1;
    targetCtx.fillRect(0, 0, W, H);
    targetCtx.fillStyle = bg2;
    targetCtx.fillRect(0, 0, W, 330);
    targetCtx.fillRect(0, H - 330, W, 330);
    targetCtx.fillStyle = acc;
    targetCtx.fillRect(0, 326, W, 8);
    targetCtx.fillRect(0, H - 334, W, 8);
  } else if (oStyle === "blurOverlay") {
    // Semi-transparent scrim so blurred video shows beneath (in preview & FFmpeg!)
    targetCtx.fillStyle = hexToRgba(bg2, 58);
    targetCtx.fillRect(0, 0, W, H);
  } else {
    targetCtx.fillStyle = bg1;
    targetCtx.fillRect(0, 0, W, H);
  }

  // Logo (freely positioned by center X/Y + size + opacity)
  let logoBottomY = null;
  if (state.outroUseLogo) {
    const cx = Number(state.outroLogoX) || 540;
    const cy = Number(state.outroLogoY) || 760;
    const maxDim = Math.max(60, Math.min(520, Number(state.outroLogoSize) || 260));
    const opacity = Math.max(0.1, Math.min(1.0, (Number(state.outroLogoOpacity) ?? 100) / 100));
    let lw = maxDim, lh = Math.round(maxDim * 0.65);
    if (logoImg) {
      const scale = Math.min(maxDim / Math.max(1, logoImg.width), maxDim / Math.max(1, logoImg.height));
      lw = logoImg.width * scale;
      lh = logoImg.height * scale;
      targetCtx.save();
      targetCtx.globalAlpha = opacity;
      targetCtx.drawImage(logoImg, cx - lw / 2, cy - lh / 2, lw, lh);
      targetCtx.restore();
      logoBottomY = cy + lh / 2;
      if (recordHits) hitBoxes.push({ id: "outroLogo", label: "아웃트로 로고", x: cx - lw / 2 - 8, y: cy - lh / 2 - 8, w: lw + 16, h: lh + 16 });
    } else if (recordHits) {
      targetCtx.save();
      targetCtx.strokeStyle = hexToRgba(acc, 80);
      targetCtx.fillStyle = "rgba(255,255,255,0.08)";
      targetCtx.setLineDash([10, 6]);
      targetCtx.lineWidth = 3;
      roundRect(targetCtx, cx - lw / 2, cy - lh / 2, lw, lh, 18);
      targetCtx.fill(); targetCtx.stroke(); targetCtx.setLineDash([]);
      targetCtx.fillStyle = "#e2e8f0";
      targetCtx.font = '700 26px "Pretendard", sans-serif';
      targetCtx.textAlign = "center"; targetCtx.textBaseline = "middle";
      targetCtx.fillText("아웃트로 로고", cx, cy);
      targetCtx.restore();
      logoBottomY = cy + lh / 2;
      hitBoxes.push({ id: "outroLogo", label: "아웃트로 로고", x: cx - lw / 2 - 8, y: cy - lh / 2 - 8, w: lw + 16, h: lh + 16 });
    }
  }

  // Outro Rich Text (same inline tags & effects as mainTitle!)
  const lines = (state.outroText || "").split("\n").filter((x) => x.trim() !== "");
  const fSize = Number(state.outroTextSize) || 56;
  const lineH = fSize * (Number(state.outroTextLineHeight) || 1.35);
  const tx = Number(state.outroTextX) || 540;
  const ty = Number(state.outroTextY) || 1090;
  const totalTextH = lines.length * lineH;
  const textTopY = ty - totalTextH / 2;

  // Optional decorative accent divider
  if (state.outroDividerOn && lines.length) {
    const divY = logoBottomY !== null && logoBottomY < textTopY - 24
      ? Math.round((logoBottomY + textTopY) / 2)
      : Math.round(textTopY - 40);
    targetCtx.save();
    targetCtx.fillStyle = acc;
    roundRect(targetCtx, tx - 90, divY - 3, 180, 6, 3);
    targetCtx.fill();
    targetCtx.restore();
  }

  if (lines.length) {
    let minX = Infinity, maxX = -Infinity;
    lines.forEach((ln, i) => {
      const res = drawRichLine(targetCtx, ln, {
        align: state.outroTextAlign || "center",
        centerX: tx,
        topY: textTopY + i * lineH,
        baseSize: fSize,
        defaultColor: state.outroTextColor || "#ffffff",
        accentColor: acc,
        hlColor: state.outroTextHlColor || acc,
        fontFamily: state.outroTextFont || "Pretendard",
        fontWeight: state.outroTextWeight || "700",
        letterSpacing: state.outroTextLetterSpacing || 0,
        strokeOn: state.outroTextStrokeOn,
        strokeW: state.outroTextStrokeW || 4,
        strokeColor: state.outroTextStrokeColor || "#0f172a",
        shadowOn: state.outroTextShadowOn,
        shadowBlur: 14,
        shadowAlpha: 55,
        glowOn: state.outroTextGlowOn,
        glowColor: state.outroTextGlowColor || "#facc15",
        glowBlur: 20,
        strikeWidth: 4,
      });
      minX = Math.min(minX, res.left);
      maxX = Math.max(maxX, res.left + res.width);
    });
    if (recordHits) {
      hitBoxes.push({
        id: "outroText",
        label: "아웃트로 문구",
        x: Math.max(8, minX - 20),
        y: Math.max(8, textTopY - 12),
        w: Math.min(W - 16, maxX - minX + 40),
        h: totalTextH + 24,
      });
    }
  }

  if (recordHits) {
    drawCenterSnapGuides(targetCtx);
    drawDragHighlight(targetCtx);
  }
}

function getPreviewCaptionText() {
  if (isPlayingPreview && videoEl.src) {
    const t = videoEl.currentTime;
    const found = currentSubs.find((s) => t >= s.start && t <= s.end);
    return found ? found.text : "";
  }
  // When paused, show the exact row user is currently editing/selected (fixes v3 bug!)
  if (currentSubs[activeSubIdx]) return currentSubs[activeSubIdx].text;
  return currentSubs[0]?.text || "";
}

function renderCanvas() {
  const W = 1080, H = 1920;
  if (showingOutroPreview) {
    drawOutroCanvas(ctx, true);
    return;
  }

  drawStaticOverlay(ctx, true);

  // Full-width subtitle band preview (mode == "band")
  if (state.capOn && state.subBgMode === "band") {
    const bh = Number(state.subBandH) || 210;
    const cy = Number(state.capY) || 1455;
    ctx.save();
    ctx.fillStyle = hexToRgba(state.capBoxColor, Number(state.capBoxAlpha) || 78);
    ctx.fillRect(0, cy - bh / 2, W, bh);
    ctx.restore();
  }

  // Timed Speech Subtitle Preview (1:1 with FFmpeg ASS position)
  if (state.capOn) {
    const capTxt = getPreviewCaptionText();
    if (capTxt) {
      const lines = wrapKoreanLines(capTxt, Number(state.capMaxChars) || 18);
      const fSize = Number(state.capSize) || 50;
      const lineH = fSize * 1.32;
      const cy = Number(state.capY) || 1515;
      const totalH = lines.length * lineH;
      const topY = cy - totalH / 2;

      ctx.save();
      const weight = state.capBold ? "700" : "400";
      const italic = state.capItalic ? "italic " : "";
      ctx.font = `${italic}${weight} ${fSize}px "${state.capFont || "Malgun Gothic"}", "Pretendard", "Noto Sans KR", sans-serif`;
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      let maxW = 0;
      lines.forEach((l) => maxW = Math.max(maxW, ctx.measureText(l).width));

      if (state.subBgMode === "box") {
        ctx.fillStyle = hexToRgba(state.capBoxColor, Number(state.capBoxAlpha) || 76);
        const padX = 24, padY = 12;
        ctx.fillRect(W / 2 - maxW / 2 - padX, topY - padY, maxW + padX * 2, totalH + padY * 2);
      }

      lines.forEach((l, idx) => {
        const ly = topY + lineH * idx + lineH / 2;
        if (state.subBgMode !== "box" && Number(state.capStrokeW) > 0) {
          ctx.strokeStyle = state.capStrokeColor || "#121212";
          ctx.lineWidth = Number(state.capStrokeW) * 2.1;
          ctx.lineJoin = "round";
          ctx.strokeText(l, W / 2, ly);
        }
        if (state.subBgMode !== "box" && Number(state.capShadow) > 0) {
          ctx.shadowColor = "rgba(0,0,0,0.82)";
          ctx.shadowBlur = Number(state.capShadow) * 4;
          ctx.shadowOffsetY = Number(state.capShadow) * 1.5;
        }
        ctx.fillStyle = state.capColor || "#ffffff";
        ctx.fillText(l, W / 2, ly);
      });
      ctx.restore();
      hitBoxes.push({ id: "caption", label: "음성 자막", x: W / 2 - maxW / 2 - 28, y: topY - 14, w: maxW + 56, h: totalH + 28 });
    }
  }

  // Magnetic Center Snap Guides (horizontal + vertical + crosshair)
  drawCenterSnapGuides(ctx);

  // Drag / Hover Highlight
  drawDragHighlight(ctx);

  // YouTube Shorts Safe Zone Guide (right buttons + bottom channel/title overlay)
  if (state.safeZoneOn) {
    ctx.save();
    ctx.strokeStyle = "rgba(239, 68, 68, 0.72)";
    ctx.fillStyle = "rgba(239, 68, 68, 0.12)";
    ctx.setLineDash([10, 8]);
    ctx.lineWidth = 3;
    // Right engagement buttons
    roundRect(ctx, W - 150, 980, 128, 600, 14);
    ctx.fill(); ctx.stroke();
    // Bottom channel name / description bar
    roundRect(ctx, 24, 1610, W - 190, 286, 14);
    ctx.fill(); ctx.stroke();
    ctx.setLineDash([]);
    ctx.fillStyle = "#fca5a5";
    ctx.font = '700 22px "Pretendard", sans-serif';
    ctx.textAlign = "center"; ctx.textBaseline = "middle";
    ctx.fillText("숏츠 버튼", W - 86, 1280);
    ctx.fillText("유튜브 숏츠 하단 UI 안전영역", (W - 142) / 2, 1860);
    ctx.restore();
  }
}

function exportOverlayPngDataUrl() {
  const off = document.createElement("canvas");
  off.width = 1080; off.height = 1920;
  drawStaticOverlay(off.getContext("2d"), false);
  return off.toDataURL("image/png");
}

function exportOutroPngDataUrl() {
  const off = document.createElement("canvas");
  off.width = 1080; off.height = 1920;
  drawOutroCanvas(off.getContext("2d"), false);
  return off.toDataURL("image/png");
}

// ---------- CSS Video Framing Preview (matches FFmpeg 1:1) ----------
function applyVideoStyle() {
  const zoom = Number(state.videoZoom || 100) / 100;
  const panX = 50 + (Number(state.videoPanX) || 0) * 0.5;
  const panY = 50 + (Number(state.videoPanY) || 0) * 0.5;
  const b = 1 + Number(state.videoBrightness || 0);
  const c = Number(state.videoContrast || 1);
  const s = Number(state.videoSaturation || 1);
  const filterStr = `brightness(${b.toFixed(2)}) contrast(${c.toFixed(2)}) saturate(${s.toFixed(2)})`;

  const layer = document.querySelector(".video-layer");
  if (showingOutroPreview && state.outroStyle === "blurOverlay") {
    layer.style.top = "0%";
    layer.style.bottom = "0%";
    videoBgEl.style.display = "none";
    videoBgEl.pause();
    videoEl.style.objectFit = "cover";
    videoEl.style.objectPosition = `${panX}% ${panY}%`;
    videoEl.style.transform = `scale(${zoom})`;
    videoEl.style.filter = `blur(14px) brightness(${Math.max(0.55, b - 0.12).toFixed(2)}) saturate(0.86)`;
  } else if (state.layout === "split") {
    const { topH, botH } = getSplitMetrics();
    layer.style.top = `${(topH / 1920) * 100}%`;
    layer.style.bottom = `${(botH / 1920) * 100}%`;
    videoBgEl.style.display = "none";
    videoBgEl.pause();
    videoEl.style.objectFit = "cover";
    videoEl.style.objectPosition = `${panX}% ${panY}%`;
    videoEl.style.transform = `scale(${zoom})`;
    videoEl.style.filter = filterStr;
  } else if (state.layout === "blur") {
    layer.style.top = "0%";
    layer.style.bottom = "0%";
    videoBgEl.style.display = "block";
    videoBgEl.style.filter = `blur(${Math.round(Number(state.blurStrength || 24) * 0.5)}px) brightness(${Math.max(0.4, b - 0.12).toFixed(2)})`;
    videoEl.style.objectFit = "contain";
    videoEl.style.objectPosition = `${panX}% ${panY}%`;
    videoEl.style.transform = `scale(${zoom})`;
    videoEl.style.filter = filterStr;
  } else {
    layer.style.top = "0%";
    layer.style.bottom = "0%";
    videoBgEl.style.display = "none";
    videoBgEl.pause();
    videoEl.style.objectFit = "cover";
    videoEl.style.objectPosition = `${panX}% ${panY}%`;
    videoEl.style.transform = `scale(${zoom})`;
    videoEl.style.filter = filterStr;
  }

  document.getElementById("splitOpts").style.display = state.layout === "split" ? "flex" : "none";
  document.getElementById("blurStrengthWrap").style.display = state.layout === "blur" ? "flex" : "none";
  document.getElementById("bandHWrap").style.display = state.subBgMode === "band" ? "flex" : "none";
}

function loadFontsAndRender() {
  renderCanvas();
  if (document.fonts && document.fonts.load) {
    Promise.all([
      document.fonts.load(`${state.titleWeight || "800"} 80px "${state.titleFont || "Pretendard"}"`),
      document.fonts.load(`700 48px "${state.capFont || "Malgun Gothic"}"`),
      document.fonts.load(`${state.outroTextWeight || "700"} 56px "${state.outroTextFont || "Pretendard"}"`),
    ]).then(() => renderCanvas()).catch(() => renderCanvas());
  }
}

// ---------- Canvas Direct Drag & Nudge ----------
function getCanvasPt(e) {
  const r = canvas.getBoundingClientRect();
  const clientX = e.touches ? e.touches[0].clientX : e.clientX;
  const clientY = e.touches ? e.touches[0].clientY : e.clientY;
  return { x: (clientX - r.left) * (1080 / r.width), y: (clientY - r.top) * (1920 / r.height) };
}

function findHit(mx, my) {
  for (let i = hitBoxes.length - 1; i >= 0; i--) {
    const b = hitBoxes[i];
    if (mx >= b.x && mx <= b.x + b.w && my >= b.y && my <= b.y + b.h) return b;
  }
  return null;
}

const TARGET_LABELS = {
  title: "타이틀", badge: "뱃지", caption: "자막", footer: "하단", logo: "로고",
  outroLogo: "아웃트로 로고", outroText: "아웃트로 문구",
};

function _snapYCenter(centerY, allowSplit = true) {
  const targets = [{ y: 960, label: "상하 중앙" }];
  if (allowSplit && !showingOutroPreview && state.layout === "split") {
    const { topH, winH } = getSplitMetrics();
    targets.push({ y: Math.round(topH + winH / 2), label: "영상영역 중앙" });
  }
  for (const t of targets) {
    if (Math.abs(centerY - t.y) < 18) return { snapped: true, y: t.y, delta: t.y - centerY, label: t.label };
  }
  return { snapped: false, y: centerY, delta: 0, label: "상하 중앙" };
}

function onPointerDown(e) {
  const pt = getCanvasPt(e);
  const hit = findHit(pt.x, pt.y);
  if (!hit) return;
  if (e.cancelable) e.preventDefault();
  draggingBox = hit;
  selectedTargetId = hit.id;
  document.getElementById("nudgeTargetLabel").textContent = TARGET_LABELS[hit.id] || hit.id;
  dragStartMouse = pt;
  if (hit.id === "logo") dragStartVal = { x: Number(state.logoX), y: Number(state.logoY) };
  else if (hit.id === "badge") dragStartVal = { x: Math.round(hit.x + 6), y: Number(state.badgeY), w: hit.w - 12 };
  else if (hit.id === "title") dragStartVal = { x: 0, y: Number(state.titleY), h: hit.h };
  else if (hit.id === "caption") dragStartVal = { x: 0, y: Number(state.capY) };
  else if (hit.id === "footer") dragStartVal = { x: 0, y: Number(state.footerY) };
  else if (hit.id === "outroLogo") dragStartVal = { x: Number(state.outroLogoX), y: Number(state.outroLogoY) };
  else if (hit.id === "outroText") dragStartVal = { x: Number(state.outroTextX), y: Number(state.outroTextY) };
  canvas.classList.add("dragging");
  document.getElementById("dragStatusText").textContent = `이동 중: ${hit.label}`;
}

function onPointerMove(e) {
  const pt = getCanvasPt(e);
  if (draggingBox) {
    if (e.cancelable) e.preventDefault();
    const dx = pt.x - dragStartMouse.x;
    const dy = pt.y - dragStartMouse.y;
    snapGuides = { vx: false, hy: false, targetX: 540, targetY: 960, yLabel: "상하 중앙" };

    if (draggingBox.id === "logo") {
      let nx = Math.round(Math.max(0, Math.min(1000, dragStartVal.x + dx)));
      let ny = Math.round(Math.max(0, Math.min(1820, dragStartVal.y + dy)));
      const lh = Number(state.logoSize) || 72;
      const lw = logoImg ? Math.round((logoImg.width / Math.max(1, logoImg.height)) * lh) : lh;
      if (state.snapGuideOn && Math.abs(nx + lw / 2 - 540) < 18) { nx = Math.round(540 - lw / 2); snapGuides.vx = true; }
      if (state.snapGuideOn) {
        const sy = _snapYCenter(ny + lh / 2, true);
        if (sy.snapped) { ny = Math.round(sy.y - lh / 2); snapGuides.hy = true; snapGuides.targetY = sy.y; snapGuides.yLabel = sy.label; }
      }
      state.logoX = nx;
      state.logoY = ny;
    } else if (draggingBox.id === "badge") {
      let nx = Math.round(Math.max(20, Math.min(980, dragStartVal.x + dx)));
      let ny = Math.round(Math.max(50, Math.min(1700, dragStartVal.y + dy)));
      const bw = dragStartVal.w || 180;
      if (Math.abs(dx) > 8 && state.badgeAlign !== "left") state.badgeAlign = "left";
      if (state.snapGuideOn && Math.abs(nx + bw / 2 - 540) < 18) {
        nx = Math.round(540 - bw / 2);
        snapGuides.vx = true;
      }
      if (state.snapGuideOn) {
        const sy = _snapYCenter(ny, true);
        if (sy.snapped) { ny = Math.round(sy.y); snapGuides.hy = true; snapGuides.targetY = sy.y; snapGuides.yLabel = sy.label; }
      }
      state.badgeX = nx;
      state.badgeY = ny;
    } else if (draggingBox.id === "title") {
      let ny = Math.round(Math.max(30, Math.min(1650, dragStartVal.y + dy)));
      const halfH = (dragStartVal.h || 120) / 2;
      if (state.snapGuideOn) {
        if ((state.titleAlign || "center") === "center") snapGuides.vx = true;
        const sy = _snapYCenter(ny + halfH - 10, true);
        if (sy.snapped) { ny = Math.round(sy.y - halfH + 10); snapGuides.hy = true; snapGuides.targetY = sy.y; snapGuides.yLabel = sy.label; }
      }
      state.titleY = ny;
    } else if (draggingBox.id === "caption") {
      let ny = Math.round(Math.max(180, Math.min(1840, dragStartVal.y + dy)));
      if (state.snapGuideOn) {
        snapGuides.vx = true;
        const sy = _snapYCenter(ny, true);
        if (sy.snapped) { ny = Math.round(sy.y); snapGuides.hy = true; snapGuides.targetY = sy.y; snapGuides.yLabel = sy.label; }
      }
      state.capY = ny;
    } else if (draggingBox.id === "footer") {
      let ny = Math.round(Math.max(180, Math.min(1870, dragStartVal.y + dy)));
      if (state.snapGuideOn) {
        snapGuides.vx = true;
        const sy = _snapYCenter(ny, true);
        if (sy.snapped) { ny = Math.round(sy.y); snapGuides.hy = true; snapGuides.targetY = sy.y; snapGuides.yLabel = sy.label; }
      }
      state.footerY = ny;
    } else if (draggingBox.id === "outroLogo") {
      let nx = Math.round(Math.max(60, Math.min(1020, dragStartVal.x + dx)));
      let ny = Math.round(Math.max(100, Math.min(1820, dragStartVal.y + dy)));
      if (state.snapGuideOn && Math.abs(nx - 540) < 18) { nx = 540; snapGuides.vx = true; }
      if (state.snapGuideOn && Math.abs(ny - 960) < 18) { ny = 960; snapGuides.hy = true; snapGuides.targetY = 960; snapGuides.yLabel = "상하 중앙"; }
      state.outroLogoX = nx;
      state.outroLogoY = ny;
    } else if (draggingBox.id === "outroText") {
      let nx = Math.round(Math.max(120, Math.min(960, dragStartVal.x + dx)));
      let ny = Math.round(Math.max(120, Math.min(1820, dragStartVal.y + dy)));
      if (state.snapGuideOn && Math.abs(nx - 540) < 18) { nx = 540; snapGuides.vx = true; }
      if (state.snapGuideOn && Math.abs(ny - 960) < 18) { ny = 960; snapGuides.hy = true; snapGuides.targetY = 960; snapGuides.yLabel = "상하 중앙"; }
      state.outroTextX = nx;
      state.outroTextY = ny;
    }
    syncInputsFromState();
    renderCanvas();
    draggingBox = hitBoxes.find((b) => b.id === draggingBox.id) || draggingBox;
  } else if (!e.touches) {
    const hit = findHit(pt.x, pt.y);
    if ((hit && !hoveredBox) || (!hit && hoveredBox) || (hit && hoveredBox && hit.id !== hoveredBox.id)) {
      hoveredBox = hit;
      renderCanvas();
      document.getElementById("dragStatusText").textContent = hit
        ? `드래그 가능: ${hit.label} (클릭 후 이동)`
        : (showingOutroPreview ? "아웃트로 로고·문구를 마우스로 드래그해 배치하세요" : "캔버스 요소를 드래그해 이동하세요 · Space 재생/정지");
    }
  }
}

function onPointerUp() {
  if (!draggingBox) return;
  draggingBox = null;
  snapGuides = { vx: false, hy: false, targetX: 540, targetY: 960, yLabel: "상하 중앙" };
  canvas.classList.remove("dragging");
  saveDraftState();
  commitHistory();
  renderCanvas();
}

canvas.addEventListener("mousedown", onPointerDown);
window.addEventListener("mousemove", onPointerMove);
window.addEventListener("mouseup", onPointerUp);
canvas.addEventListener("touchstart", onPointerDown, { passive: false });
window.addEventListener("touchmove", onPointerMove, { passive: false });
window.addEventListener("touchend", onPointerUp);

// ---------- Two-way Input Binding ----------
const VALUE_IDS = [
  "clipStart", "clipEnd", "badgeText", "badgeStyle", "badgeAlign", "badgeBg", "badgeColor", "badgeSize", "badgeRadius", "badgeX", "badgeY",
  "mainTitle", "footerText", "titleFont", "titleWeight", "titleSize", "lineHeight", "letterSpacing", "titleAlign", "titleColor", "accentColor", "hlColor",
  "titleStrokeW", "titleStrokeColor", "titleShadowBlur", "titleShadowAlpha", "titleGlowColor", "titleGlowBlur", "strikeWidth", "titleY",
  "capFont", "capMaxChars", "capSize", "capColor", "capStrokeColor", "capStrokeW", "capShadow", "subBgMode", "capBoxColor", "capBoxAlpha", "subBandH", "capY",
  "layout", "blurStrength", "splitTopPct", "splitBottomPct", "splitTopColor", "splitBottomColor",
  "videoZoom", "videoPanX", "videoPanY", "videoBrightness", "videoContrast", "videoSaturation",
  "vignetteColor", "vigTop", "vigBottom", "frameColor", "frameAlpha",
  "footerY", "footerSize", "footerColor", "logoX", "logoY", "logoSize", "logoOpacity",
  "bgmFile", "bgmVolume", "bgmFadeIn", "fadeOutSec",
  "outroStyle", "outroTransition", "outroDuration", "outroBgColor", "outroBgColor2", "outroAccentColor",
  "outroLogoX", "outroLogoY", "outroLogoSize", "outroLogoOpacity",
  "outroText", "outroTextFont", "outroTextWeight", "outroTextSize", "outroTextLineHeight", "outroTextLetterSpacing",
  "outroTextAlign", "outroTextColor", "outroTextHlColor", "outroTextX", "outroTextY",
  "outroTextStrokeW", "outroTextStrokeColor", "outroTextGlowColor",
];

const CHECK_IDS = [
  "badgeOn", "titleOn", "titleStrokeOn", "titleShadowOn", "titleGlowOn",
  "capOn", "capBold", "capItalic",
  "splitTextureOn", "splitDividerOn", "vignetteOn", "frameOn", "footerOn", "logoOn",
  "bgmDucking", "voiceLoudnorm", "fadeOut",
  "outroEnabled", "outroUseLogo", "outroDividerOn",
  "outroTextStrokeOn", "outroTextShadowOn", "outroTextGlowOn",
  "thumbCleanNoSub", "safeZoneOn", "dragGuideOn", "snapGuideOn",
];

const HINT_SUFFIX = {
  badgeRadius: "", badgeSize: "", badgeX: "", badgeY: "",
  titleSize: "", lineHeight: "", letterSpacing: "", titleStrokeW: "", titleShadowBlur: "", titleShadowAlpha: "%",
  titleGlowBlur: "", strikeWidth: "", titleY: "",
  capMaxChars: "자", capSize: "", capStrokeW: "", capShadow: "", capBoxAlpha: "%", subBandH: "", capY: "",
  blurStrength: "", splitTopPct: "%", splitBottomPct: "%",
  videoZoom: "%", videoPanX: "%", videoPanY: "%", videoBrightness: "", videoContrast: "", videoSaturation: "",
  vigTop: "%", vigBottom: "%", frameAlpha: "%",
  footerY: "", footerSize: "", logoX: "", logoY: "", logoSize: "", logoOpacity: "%",
  bgmVolume: "%", bgmFadeIn: "s", fadeOutSec: "s",
  outroDuration: "s", outroLogoX: "", outroLogoY: "", outroLogoSize: "", outroLogoOpacity: "%",
  outroTextSize: "", outroTextLineHeight: "", outroTextLetterSpacing: "", outroTextX: "", outroTextY: "", outroTextStrokeW: "",
};

function syncInputsFromState() {
  VALUE_IDS.forEach((id) => {
    const el = document.getElementById(id);
    if (el && state[id] !== undefined) el.value = state[id];
  });
  CHECK_IDS.forEach((id) => {
    const el = document.getElementById(id);
    if (el && state[id] !== undefined) el.checked = !!state[id];
  });
  Object.keys(HINT_SUFFIX).forEach((k) => {
    const sp = document.getElementById(k + "Val");
    if (sp && state[k] !== undefined) sp.textContent = state[k] + HINT_SUFFIX[k];
  });
  document.getElementById("accentDotPreview").style.background = state.accentColor || "#e89238";
  const oDot = document.getElementById("outroAccentDotPreview");
  if (oDot) oDot.style.background = state.outroAccentColor || "#f3c84b";
  document.getElementById("startFmt").textContent = fmtTime(state.clipStart);
  document.getElementById("endFmt").textContent = fmtTime(state.clipEnd);
  const dur = Math.max(0, Number(state.clipEnd) - Number(state.clipStart));
  document.getElementById("durBadge").textContent = `선택 길이: ${dur.toFixed(1)}초`;
  document.querySelectorAll(".p-btn[data-preset]").forEach((b) => {
    b.classList.toggle("active", b.dataset.preset === state.activePreset);
  });
  const oBtn = document.getElementById("outroPreviewBtn");
  if (oBtn) {
    oBtn.classList.toggle("outro-preview-active", showingOutroPreview);
    oBtn.textContent = showingOutroPreview ? "본문 화면 보기" : "아웃트로 미리보기 · 드래그 편집";
  }
  updateBgmMetaBox();
}

function bindControls() {
  VALUE_IDS.forEach((id) => {
    const el = document.getElementById(id);
    if (!el) return;
    el.addEventListener("input", () => {
      state[id] = (el.type === "range" || el.type === "number") ? Number(el.value) : el.value;
      if (id === "clipStart" && videoEl.src) seekToSec(state.clipStart);
      if (id === "bgmFile" || id === "bgmVolume") updateBgmAudioSource();
      if (["layout", "blurStrength", "splitTopPct", "splitBottomPct", "videoZoom", "videoPanX", "videoPanY", "videoBrightness", "videoContrast", "videoSaturation", "subBgMode", "outroStyle"].includes(id)) {
        applyVideoStyle();
      }
      syncInputsFromState();
      if (["titleFont", "titleWeight", "capFont", "outroTextFont", "outroTextWeight"].includes(id)) loadFontsAndRender();
      else renderCanvas();
      saveDraftState();
      if (el.tagName === "SELECT") commitHistory();
      else scheduleHistory(320);
    });
  });

  CHECK_IDS.forEach((id) => {
    const el = document.getElementById(id);
    if (!el) return;
    el.addEventListener("change", () => {
      state[id] = el.checked;
      applyVideoStyle();
      renderCanvas();
      saveDraftState();
      commitHistory();
    });
  });

  // 5 Sidebar Tabs
  document.querySelectorAll(".tab-btn").forEach((btn) => {
    btn.onclick = () => {
      document.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
      document.querySelectorAll(".tab-pane").forEach((p) => p.classList.remove("active"));
      btn.classList.add("active");
      document.getElementById(btn.dataset.tab).classList.add("active");
    };
  });

  // Settings Modal Tabs
  document.querySelectorAll(".modal-tab-btn").forEach((btn) => {
    btn.onclick = () => {
      document.querySelectorAll(".modal-tab-btn").forEach((b) => b.classList.remove("active"));
      document.querySelectorAll(".modal-tab-pane").forEach((p) => p.classList.remove("active"));
      btn.classList.add("active");
      document.getElementById(btn.dataset.mtab).classList.add("active");
    };
  });

  // Built-in Style Presets (NEVER overwrite sermon content!)
  document.querySelectorAll(".p-btn[data-preset]").forEach((btn) => {
    btn.onclick = () => {
      const preset = STYLE_PRESETS[btn.dataset.preset];
      if (!preset) return;
      Object.keys(preset).forEach((k) => { if (!CONTENT_KEYS.includes(k)) state[k] = preset[k]; });
      showingOutroPreview = false;
      syncInputsFromState();
      applyVideoStyle();
      loadFontsAndRender();
      saveDraftState();
      commitHistory();
      showToast(`"${btn.textContent}" 스타일 적용 (문구·자막 유지)`);
    };
  });

  // Custom Presets
  document.getElementById("saveMyPresetBtn").onclick = () => {
    document.getElementById("newPresetName").value = "";
    document.getElementById("savePresetModal").classList.add("open");
  };
  document.getElementById("myPresetSelect").addEventListener("change", (e) => {
    const found = listMyPresets().find((p) => p.name === e.target.value);
    if (!found) return;
    Object.keys(found.data).forEach((k) => { if (!CONTENT_KEYS.includes(k)) state[k] = found.data[k]; });
    state.activePreset = "";
    syncInputsFromState();
    applyVideoStyle();
    updateBgmAudioSource();
    loadFontsAndRender();
    saveDraftState();
    commitHistory();
    showToast(`"${found.name}" 프리셋 적용 완료!`);
  });
  document.getElementById("deleteMyPresetBtn").onclick = () => {
    const name = document.getElementById("myPresetSelect").value;
    if (!name) return showToast("삭제할 프리셋을 선택해 주세요.", true);
    if (!confirm(`"${name}" 프리셋을 삭제할까요?`)) return;
    const next = listMyPresets().filter((p) => p.name !== name);
    localStorage.setItem(STORAGE_PRESETS_KEY, JSON.stringify(next));
    refreshMyPresetsDropdown();
    showToast("프리셋을 삭제했습니다.");
  };

  // Inline Rich Text Toolbar (Main Title)
  document.querySelectorAll(".it-btn[data-wrap]").forEach((btn) => {
    btn.onclick = () => {
      const [o, c] = btn.dataset.wrap.split("|");
      wrapMainTitle(o, c);
    };
  });
  document.getElementById("applyCustomColorBtn").onclick = () => {
    wrapMainTitle(`{${document.getElementById("customInlineColor").value}}`, "{/}");
  };
  document.getElementById("stripTagsBtn").onclick = () => {
    const ta = document.getElementById("mainTitle");
    ta.value = ta.value.replace(/\{(\/?(c|big|sm|hl|box|ds|s)?|#[0-9a-fA-F]{3,6})\}/g, "");
    state.mainTitle = ta.value;
    renderCanvas(); saveDraftState(); commitHistory();
  };

  // Inline Rich Text Toolbar (Outro Text)
  document.querySelectorAll(".it-btn[data-outro-wrap]").forEach((btn) => {
    btn.onclick = () => {
      const [o, c] = btn.dataset.outroWrap.split("|");
      wrapOutroText(o, c);
    };
  });
  document.getElementById("applyOutroCustomColorBtn")?.addEventListener("click", () => {
    wrapOutroText(`{${document.getElementById("customOutroInlineColor").value}}`, "{/}");
  });
  document.getElementById("stripOutroTagsBtn")?.addEventListener("click", () => {
    const ta = document.getElementById("outroText");
    ta.value = ta.value.replace(/\{(\/?(c|big|sm|hl|box|ds|s)?|#[0-9a-fA-F]{3,6})\}/g, "");
    state.outroText = ta.value;
    renderCanvas(); saveDraftState(); commitHistory();
  });

  // Nudge Pad (supports main elements + outro elements!)
  document.querySelectorAll(".nudge-btn").forEach((btn) => {
    btn.onclick = () => {
      const [dx, dy] = btn.dataset.nudge.split(",").map(Number);
      if (selectedTargetId === "title") state.titleY = Math.max(30, Math.min(1650, state.titleY + dy * nudgeStep));
      else if (selectedTargetId === "badge") { state.badgeX += dx * nudgeStep; state.badgeY += dy * nudgeStep; }
      else if (selectedTargetId === "caption") state.capY += dy * nudgeStep;
      else if (selectedTargetId === "footer") state.footerY += dy * nudgeStep;
      else if (selectedTargetId === "logo") { state.logoX += dx * nudgeStep; state.logoY += dy * nudgeStep; }
      else if (selectedTargetId === "outroLogo") {
        state.outroLogoX = Math.max(60, Math.min(1020, Number(state.outroLogoX) + dx * nudgeStep));
        state.outroLogoY = Math.max(100, Math.min(1820, Number(state.outroLogoY) + dy * nudgeStep));
      } else if (selectedTargetId === "outroText") {
        state.outroTextX = Math.max(120, Math.min(960, Number(state.outroTextX) + dx * nudgeStep));
        state.outroTextY = Math.max(120, Math.min(1820, Number(state.outroTextY) + dy * nudgeStep));
      }
      syncInputsFromState(); renderCanvas(); saveDraftState(); scheduleHistory(250);
    };
  });
  document.getElementById("nudgeStepToggle").onclick = () => {
    nudgeStep = nudgeStep === 4 ? 16 : 4;
    document.getElementById("nudgeStepToggle").textContent = `${nudgeStep}px`;
  };

  // Undo / Redo & Korean-safe hotkeys + Space play
  document.getElementById("undoBtn").onclick = undo;
  document.getElementById("redoBtn").onclick = redo;
  window.addEventListener("keydown", (e) => {
    if ((e.ctrlKey || e.metaKey) && !e.altKey) {
      const isZ = e.code === "KeyZ" || e.key.toLowerCase() === "z";
      const isY = e.code === "KeyY" || e.key.toLowerCase() === "y";
      if (isZ && !e.shiftKey) { e.preventDefault(); undo(); return; }
      if ((isZ && e.shiftKey) || isY) { e.preventDefault(); redo(); return; }
    }
    if (e.code === "Space" && !["INPUT", "TEXTAREA", "SELECT", "BUTTON"].includes(e.target.tagName)) {
      if (currentJob && videoEl.src) { e.preventDefault(); togglePreviewPlay(); }
    }
  });

  // Import JSON
  document.getElementById("importJsonInput").addEventListener("change", (e) => {
    const f = e.target.files[0]; if (!f) return;
    const r = new FileReader();
    r.onload = (ev) => {
      try {
        const loaded = JSON.parse(ev.target.result);
        state = { ...DEFAULT_STATE, ...loaded };
        syncInputsFromState(); applyVideoStyle(); loadLogoImageFromState(); loadFontsAndRender();
        saveDraftState(); commitHistory(); showToast("설정을 복원했습니다!");
      } catch { showToast("올바른 JSON 파일이 아닙니다.", true); }
    };
    r.readAsText(f);
    e.target.value = "";
  });

  // Video Preview Sync
  videoEl.addEventListener("timeupdate", () => {
    const s = Number(state.clipStart) || 0;
    const e = Number(state.clipEnd) || 60;
    const cur = videoEl.currentTime;
    if (isPlayingPreview && e > s && cur >= e) {
      pausePreviewPlay();
      videoEl.currentTime = s;
      return;
    }
    const scrub = document.getElementById("clipScrubber");
    scrub.min = s; scrub.max = Math.max(s + 1, e); scrub.value = cur;
    document.getElementById("timeReadout").textContent = `${fmtTime(cur)} / ${fmtTime(e)}`;
    highlightCurrentSubRow(cur);
    if (state.layout === "blur" && Math.abs(videoBgEl.currentTime - cur) > 0.25) {
      videoBgEl.currentTime = cur;
    }
    renderCanvas();
  });

  document.getElementById("clipScrubber").addEventListener("input", (e) => {
    const t = Number(e.target.value);
    if (videoEl.src) {
      videoEl.currentTime = t;
      if (state.layout === "blur") videoBgEl.currentTime = t;
    }
    renderCanvas();
  });
}

function wrapMainTitle(openTag, closeTag) {
  const ta = document.getElementById("mainTitle");
  const s = ta.selectionStart, e = ta.selectionEnd, v = ta.value;
  if (s === e) {
    ta.value = v.slice(0, s) + openTag + "강조" + closeTag + v.slice(e);
    ta.focus(); ta.setSelectionRange(s + openTag.length, s + openTag.length + 2);
  } else {
    ta.value = v.slice(0, s) + openTag + v.slice(s, e) + closeTag + v.slice(e);
    ta.focus(); ta.setSelectionRange(s, e + openTag.length + closeTag.length);
  }
  state.mainTitle = ta.value;
  renderCanvas(); saveDraftState(); commitHistory();
}

function wrapOutroText(openTag, closeTag) {
  const ta = document.getElementById("outroText");
  if (!ta) return;
  const s = ta.selectionStart, e = ta.selectionEnd, v = ta.value;
  if (s === e) {
    ta.value = v.slice(0, s) + openTag + "강조" + closeTag + v.slice(e);
    ta.focus(); ta.setSelectionRange(s + openTag.length, s + openTag.length + 2);
  } else {
    ta.value = v.slice(0, s) + openTag + v.slice(s, e) + closeTag + v.slice(e);
    ta.focus(); ta.setSelectionRange(s, e + openTag.length + closeTag.length);
  }
  state.outroText = ta.value;
  renderCanvas(); saveDraftState(); commitHistory();
}

function centerOutroTarget(kind) {
  if (kind === "logo") {
    state.outroLogoX = 540;
    state.outroLogoY = state.outroText.trim() ? 760 : 960;
    selectedTargetId = "outroLogo";
  } else {
    state.outroTextX = 540;
    state.outroTextY = state.outroUseLogo ? 1090 : 960;
    selectedTargetId = "outroText";
  }
  document.getElementById("nudgeTargetLabel").textContent = TARGET_LABELS[selectedTargetId] || selectedTargetId;
  syncInputsFromState();
  renderCanvas();
  saveDraftState();
  commitHistory();
  showToast(kind === "logo" ? "아웃트로 로고를 중앙으로 맞췄습니다." : "아웃트로 문구를 중앙으로 맞췄습니다.");
}

function applySubPosPreset(preset) {
  if (preset === "top") state.capY = Math.round(1920 * 0.30);
  else if (preset === "middle") state.capY = Math.round(1920 * 0.54);
  else if (preset === "bottom") state.capY = Math.round(1920 * (state.layout === "split" ? 0.79 : 0.76));
  else return;
  syncInputsFromState(); renderCanvas(); saveDraftState(); commitHistory();
}

function refreshMyPresetsDropdown(selected = "") {
  const sel = document.getElementById("myPresetSelect");
  const list = listMyPresets();
  sel.innerHTML = `<option value="">⭐ 저장된 내 프리셋 (${list.length}개)</option>`;
  list.forEach((p) => {
    const opt = document.createElement("option");
    opt.value = p.name; opt.textContent = `★ ${p.name}`;
    if (p.name === selected) opt.selected = true;
    sel.appendChild(opt);
  });
}

function closeSavePresetModal() { document.getElementById("savePresetModal").classList.remove("open"); }
function confirmSavePreset() {
  const name = document.getElementById("newPresetName").value.trim();
  if (!name) return showToast("프리셋 이름을 입력해 주세요.", true);
  const styleOnly = {};
  Object.keys(state).forEach((k) => { if (!CONTENT_KEYS.includes(k)) styleOnly[k] = state[k]; });
  const list = listMyPresets().filter((p) => p.name !== name);
  list.unshift({ name, savedAt: new Date().toISOString(), data: styleOnly });
  localStorage.setItem(STORAGE_PRESETS_KEY, JSON.stringify(list));
  refreshMyPresetsDropdown(name);
  closeSavePresetModal();
  showToast(`"${name}" 프리셋 저장 완료!`);
}

function exportSettingsJson() {
  const blob = new Blob([JSON.stringify(state, null, 2)], { type: "application/json" });
  const a = document.createElement("a");
  a.download = "설교숏츠_설정백업_v4.json";
  a.href = URL.createObjectURL(blob);
  a.click();
  showToast("설정을 JSON으로 백업했습니다.");
}

function resetDesign() {
  if (!confirm("모든 디자인·BGM 설정을 기본값으로 되돌릴까요?")) return;
  const keepContent = {};
  CONTENT_KEYS.forEach((k) => keepContent[k] = state[k]);
  state = { ...DEFAULT_STATE, ...keepContent };
  showingOutroPreview = false;
  syncInputsFromState(); applyVideoStyle(); loadLogoImageFromState(); loadFontsAndRender();
  saveDraftState(); commitHistory(); showToast("기본 디자인으로 초기화되었습니다.");
}

function saveCurrentAsMyDefault() {
  saveDraftState();
  showToast("현재 스타일 설정이 자동 기본값으로 저장되었습니다!");
}

// ---------- Playback & Audio Controls ----------
function togglePreviewPlay() {
  if (!currentJob || !videoEl.src) return showToast("먼저 1번 탭에서 설교 영상을 분석하거나 불러와 주세요.", true);
  if (isPlayingPreview) pausePreviewPlay();
  else startPreviewPlay();
}

function startPreviewPlay() {
  if (isAuditioningBgm) stopBgmAudition();
  showingOutroPreview = false;
  const s = Number(state.clipStart) || 0;
  const e = Number(state.clipEnd) || 60;
  if (videoEl.currentTime < s || videoEl.currentTime >= e - 0.15) {
    videoEl.currentTime = s;
    if (state.layout === "blur") videoBgEl.currentTime = s;
  }
  videoEl.play().catch(() => {});
  if (state.layout === "blur") videoBgEl.play().catch(() => {});
  if (state.bgmFile && Number(state.bgmVolume) > 0) {
    updateBgmAudioSource();
    bgmAudio.currentTime = Math.max(0, videoEl.currentTime - s);
    bgmAudio.play().catch(() => {});
  }
  isPlayingPreview = true;
  document.getElementById("playToggleBtn").textContent = "⏸ 일시정지";
}

function pausePreviewPlay() {
  videoEl.pause();
  videoBgEl.pause();
  if (!isAuditioningBgm) bgmAudio.pause();
  isPlayingPreview = false;
  document.getElementById("playToggleBtn").textContent = "▶ 미리 재생";
}

function toggleOutroPreview() {
  showingOutroPreview = !showingOutroPreview;
  if (showingOutroPreview) {
    pausePreviewPlay();
    showToast("아웃트로 미리보기 중 — 캔버스에서 로고와 문구를 직접 드래그하세요!");
  }
  const btn = document.getElementById("outroPreviewBtn");
  if (btn) {
    btn.classList.toggle("outro-preview-active", showingOutroPreview);
    btn.textContent = showingOutroPreview ? "본문 화면 보기" : "아웃트로 미리보기 · 드래그 편집";
  }
  applyVideoStyle();
  renderCanvas();
}

function seekToSec(sec) {
  if (!videoEl.src) return;
  videoEl.currentTime = sec;
  if (state.layout === "blur") videoBgEl.currentTime = sec;
  renderCanvas();
}

function updateBgmAudioSource() {
  if (state.bgmFile) {
    const url = `/api/bgm/${encodeURIComponent(state.bgmFile)}`;
    if (!bgmAudio.src.endsWith(url)) bgmAudio.src = url;
    bgmAudio.volume = Math.min(1, Number(state.bgmVolume || 0) / 100);
  } else {
    bgmAudio.pause();
    bgmAudio.removeAttribute("src");
    isAuditioningBgm = false;
    document.getElementById("bgmAuditionBtn").textContent = "♪ BGM 단독 듣기";
  }
}

function toggleBgmAudition() {
  if (!state.bgmFile) return showToast("먼저 배경음악을 선택해 주세요.", true);
  if (isAuditioningBgm) {
    stopBgmAudition();
  } else {
    if (isPlayingPreview) pausePreviewPlay();
    updateBgmAudioSource();
    bgmAudio.volume = Math.max(0.15, Math.min(1, Number(state.bgmVolume || 12) / 100));
    bgmAudio.play().catch(() => {});
    isAuditioningBgm = true;
    document.getElementById("bgmAuditionBtn").textContent = "⏹ BGM 정지";
  }
}

function stopBgmAudition() {
  bgmAudio.pause();
  isAuditioningBgm = false;
  document.getElementById("bgmAuditionBtn").textContent = "♪ BGM 단독 듣기";
}

function updateBgmMetaBox() {
  const box = document.getElementById("bgmMetaBox");
  const tr = bgmTracks.find((x) => x.filename === state.bgmFile);
  if (!tr) { box.style.display = "none"; return; }
  box.style.display = "block";
  box.innerHTML = `<span class="mood-pill">${escapeHtml(tr.mood)}</span>`
    + (tr.bpm ? `<strong>${escapeHtml(tr.bpm)} BPM</strong> · ` : "")
    + (tr.key ? `${escapeHtml(tr.key)} · ` : "")
    + (tr.duration_sec ? `${escapeHtml(tr.duration_sec)}초` : "")
    + (tr.description ? `<div style="margin-top:4px; color:#94a3b8;">${escapeHtml(tr.description)}</div>` : "");
}

function captureThumbTime() {
  if (!currentJob || !videoEl.src) return showToast("먼저 영상을 불러와 주세요.", true);
  const rel = Math.max(0, Number((videoEl.currentTime - Number(state.clipStart || 0)).toFixed(2)));
  thumbTimeSec = rel;
  document.getElementById("thumbTimeInfo").textContent = `지정됨: 시작 후 ${rel.toFixed(1)}초`;
  showToast(`썸네일 시점을 ${rel.toFixed(1)}초로 지정했습니다.`);
}

// ---------- Progress Polling ----------
function pollProgress(taskId, ui, onDone, onError) {
  const timer = setInterval(async () => {
    try {
      const p = await fetch(`/api/progress/${encodeURIComponent(taskId)}`).then((r) => r.json());
      if (p.status === "unknown") return;
      document.getElementById(ui.stage).textContent = p.stage || "진행 중";
      document.getElementById(ui.pct).textContent = `${Math.round(p.percent || 0)}%`;
      document.getElementById(ui.fill).style.width = `${Math.min(100, p.percent || 0)}%`;
      document.getElementById(ui.msg).textContent = p.message || "";
      if (ui.eta) {
        document.getElementById(ui.eta).textContent = p.status === "done"
          ? `총 ${p.elapsed_sec || 0}초 소요`
          : `${fmtEta(p.eta_sec)} (경과 ${p.elapsed_sec || 0}초)`;
      }
      if (p.status === "done") { clearInterval(timer); onDone(p.result); }
      else if (p.status === "error") { clearInterval(timer); onError(p.error || "알 수 없는 오류"); }
    } catch {}
  }, 800);
}

function updateEncoderDiagHint(encoders, diags, recommended) {
  const hint = document.getElementById("encoderDiagHint");
  if (!hint) return;
  const hw = (encoders || []).filter((e) => e.id !== "cpu");
  if (hw.length > 0) {
    const label = hw.map((e) => e.label).join(", ");
    hint.textContent = `✓ 하드웨어 가속 활성: ${label}`;
    hint.className = "val-hint diag-hint ok";
    return;
  }
  const nvReason = diags && diags.nvenc ? String(diags.nvenc) : "";
  if (nvReason && nvReason !== "FFmpeg 빌드에 미포함") {
    hint.textContent = `CPU 모드 사용 중 · NVIDIA 감지 참고: ${nvReason}`;
  } else {
    hint.textContent = "CPU(libx264) 모드로 동작 중 · NVIDIA/Intel/AMD GPU가 있다면 드라이버 업데이트 후 [↻ GPU 재조회]를 눌러보세요.";
  }
  hint.className = "val-hint diag-hint";
}

async function refreshEncoders() {
  const btn = document.getElementById("refreshGpuBtn");
  if (btn) { btn.disabled = true; btn.textContent = "조회 중..."; }
  try {
    const res = await fetch("/api/encoders/refresh", { method: "POST" }).then((r) => r.json());
    const encSel = document.getElementById("encoder");
    const prevVal = encSel.value;
    encSel.innerHTML = '<option value="auto">자동 감지 (추천)</option>';
    (res.encoders || []).forEach((e) => {
      const opt = document.createElement("option");
      opt.value = e.id; opt.textContent = e.label;
      encSel.appendChild(opt);
    });
    if ([...encSel.options].some((o) => o.value === prevVal)) encSel.value = prevVal;
    updateEncoderDiagHint(res.encoders, res.encoder_diagnostics, res.recommended);
    const recLbl = (res.encoders || []).find((e) => e.id === res.recommended)?.label || "CPU";
    showToast(`렌더링 장치 재조회 완료: ${recLbl}`);
  } catch {
    showToast("GPU 재조회에 실패했습니다.", true);
  } finally {
    if (btn) { btn.disabled = false; btn.textContent = "↻ GPU 재조회"; }
  }
}

// ---------- API Loaders ----------
async function loadSystemInfo() {
  try {
    const sys = await fetch("/api/system-info").then((r) => r.json());
    if (sys.app_version) {
      const vt = document.getElementById("appVersionTag");
      if (vt) vt.textContent = `v${sys.app_version}`;
      const ub = document.getElementById("updCurrentVerBadge");
      if (ub) ub.textContent = `현재 v${sys.app_version}`;
    }
    const encSel = document.getElementById("encoder");
    const prevEnc = encSel.value;
    encSel.innerHTML = '<option value="auto">자동 감지 (추천)</option>';
    sys.encoders.forEach((e) => {
      const opt = document.createElement("option");
      opt.value = e.id; opt.textContent = e.label;
      encSel.appendChild(opt);
    });
    if ([...encSel.options].some((o) => o.value === prevEnc)) encSel.value = prevEnc;
    updateEncoderDiagHint(sys.encoders, sys.encoder_diagnostics, sys.recommended);

    const qSel = document.getElementById("quality");
    qSel.innerHTML = "";
    sys.qualities.forEach((q) => {
      const opt = document.createElement("option");
      opt.value = q.id; opt.textContent = q.label;
      if (q.id === "high") opt.selected = true;
      qSel.appendChild(opt);
    });

    const recLabel = sys.encoders.find((e) => e.id === sys.recommended)?.label || "CPU";
    const badge = document.getElementById("sysBadge");
    const setBtn = document.getElementById("openSettingsBtn");
    if (!sys.has_gemini_key) {
      badge.textContent = "⚠ API 키 미설정 (클릭해서 1분 등록)";
      badge.classList.add("warn");
      badge.style.cursor = "pointer";
      badge.onclick = openSettingsModal;
      setBtn.classList.add("needs-key");
      // Auto-open gentle setup modal on first run
      if (!sessionStorage.getItem("ssV4_seenSetup")) {
        sessionStorage.setItem("ssV4_seenSetup", "1");
        setTimeout(() => openSettingsModal(), 450);
      }
    } else {
      const modeLbl = sys.active_stt_engine === "groq" ? "Groq+Gemini 초고속" : sys.active_stt_engine === "gemini" ? "Gemini 단독(키1개)" : "로컬Whisper";
      badge.textContent = `${recLabel} · ${modeLbl}`;
      badge.classList.remove("warn");
      badge.style.cursor = "default";
      badge.onclick = null;
      setBtn.classList.remove("needs-key");
    }
    renderEngineList(sys.engines);
  } catch {
    document.getElementById("sysBadge").textContent = "서버 연결 대기 중";
  }
}

async function loadBgmList() {
  try {
    const res = await fetch("/api/bgm-list").then((r) => r.json());
    bgmTracks = res.tracks || [];
    const lbl = document.getElementById("bgmCountLabel");
    if (lbl) lbl.textContent = `저작권 프리 ${bgmTracks.filter((x) => x.builtin).length || bgmTracks.length}곡`;
    const sel = document.getElementById("bgmFile");
    const prev = state.bgmFile || "";
    sel.innerHTML = '<option value="">배경음악 없음</option>';
    bgmTracks.forEach((tr) => {
      const opt = document.createElement("option");
      opt.value = tr.filename;
      opt.textContent = `${tr.title} — ${tr.mood}` + (tr.duration_sec ? ` (${tr.duration_sec}s)` : "");
      sel.appendChild(opt);
    });
    if (prev && bgmTracks.some((x) => x.filename === prev)) sel.value = prev;
    else if (!prev && bgmTracks.length > 0 && !localStorage.getItem(STORAGE_DRAFT_KEY)) {
      state.bgmFile = bgmTracks[0].filename;
      sel.value = state.bgmFile;
    }
    updateBgmMetaBox();
  } catch {}
}

async function uploadBgmFile(input) {
  if (!input.files.length) return;
  const fd = new FormData();
  fd.append("file", input.files[0]);
  const res = await fetch("/api/upload-bgm", { method: "POST", body: fd });
  if (!res.ok) return showToast("BGM 업로드 실패 (MP3/WAV/M4A/OGG)", true);
  const data = await res.json();
  await loadBgmList();
  state.bgmFile = data.filename;
  syncInputsFromState();
  updateBgmAudioSource();
  showToast("BGM 파일이 추가되었습니다!");
  input.value = "";
}

async function recommendBgmVolume() {
  if (!state.bgmFile) return showToast("먼저 배경음악을 선택해 주세요.", true);
  const info = document.getElementById("bgmRecInfo");
  info.textContent = "음량 밸런스(dB) 분석 중...";
  try {
    const res = await fetch("/api/recommend-bgm-volume", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        job_id: currentJob?.job_id || "",
        start: Number(state.clipStart || 0),
        end: Number(state.clipEnd || 30),
        bgm_file: state.bgmFile,
        voice_loudnorm: !!state.voiceLoudnorm,
      }),
    }).then((r) => r.json());
    state.bgmVolume = res.recommended_volume_pct;
    syncInputsFromState();
    updateBgmAudioSource();
    info.textContent = `권장 ${res.recommended_volume_pct}% (${res.reason})`;
    showToast(`추천 BGM 볼륨 ${res.recommended_volume_pct}% 적용됨`);
  } catch {
    info.textContent = "자동 측정 실패";
  }
}

async function loadLogos() {
  try {
    const res = await fetch("/api/logos").then((r) => r.json());
    logoFiles = res.files || [];
    const strip = document.getElementById("logoQuickStrip");
    strip.innerHTML = "";
    logoFiles.forEach((f) => {
      const chip = document.createElement("div");
      chip.className = "asset-chip" + (state.logoFile === f && state.logoOn ? " active" : "");
      chip.title = f;
      const img = document.createElement("img");
      img.src = `/api/logos/${encodeURIComponent(f)}`;
      chip.onclick = () => {
        state.logoFile = f; state.logoOn = true;
        loadLogoImageFromState(); syncInputsFromState(); loadLogos();
        saveDraftState(); commitHistory();
      };
      const del = document.createElement("button");
      del.className = "del-x"; del.textContent = "✕"; del.title = "로고 삭제";
      del.onclick = async (e) => {
        e.stopPropagation();
        if (!confirm(`"${f}" 로고를 삭제할까요?`)) return;
        await fetch(`/api/logos/${encodeURIComponent(f)}`, { method: "DELETE" });
        if (state.logoFile === f) { state.logoFile = ""; state.logoOn = false; logoImg = null; }
        loadLogos(); renderCanvas();
      };
      chip.appendChild(img); chip.appendChild(del);
      strip.appendChild(chip);
    });
  } catch {}
}

function loadLogoImageFromState() {
  if (!state.logoFile) { logoImg = null; return; }
  const img = new Image();
  img.onload = () => { logoImg = img; renderCanvas(); };
  img.onerror = () => { logoImg = null; renderCanvas(); };
  img.src = `/api/logos/${encodeURIComponent(state.logoFile)}`;
}

async function uploadLogoFile(input) {
  if (!input.files.length) return;
  const fd = new FormData(); fd.append("file", input.files[0]);
  const res = await fetch("/api/upload-logo", { method: "POST", body: fd });
  if (!res.ok) return showToast("로고 업로드 실패", true);
  const data = await res.json();
  state.logoFile = data.filename; state.logoOn = true;
  loadLogoImageFromState();
  await loadLogos();
  syncInputsFromState(); saveDraftState(); commitHistory();
  showToast("로고가 등록되었습니다!");
  input.value = "";
}

function clearLogoSelection() {
  state.logoOn = false;
  syncInputsFromState(); loadLogos(); renderCanvas(); saveDraftState(); commitHistory();
}

function snapLogo(pos) {
  const lh = Number(state.logoSize) || 72;
  const lw = logoImg ? Math.round((logoImg.width / Math.max(1, logoImg.height)) * lh) : lh;
  if (pos === "tl") { state.logoX = 52; state.logoY = 60; }
  else if (pos === "tc") { state.logoX = Math.round(540 - lw / 2); state.logoY = 54; }
  else if (pos === "tr") { state.logoX = Math.max(0, 1028 - lw); state.logoY = 60; }
  else if (pos === "bc") { state.logoX = Math.round(540 - lw / 2); state.logoY = 1656; }
  else if (pos === "br") { state.logoX = Math.max(0, 1028 - lw); state.logoY = 1660; }
  state.logoOn = true;
  syncInputsFromState(); renderCanvas(); saveDraftState(); commitHistory();
}

// ---------- Jobs & Subtitles ----------
function setSourceMode(mode) {
  sourceMode = mode;
  document.getElementById("srcTabYt").classList.toggle("active", mode === "youtube");
  document.getElementById("srcTabFile").classList.toggle("active", mode === "upload");
  document.getElementById("srcPaneYt").style.display = mode === "youtube" ? "flex" : "none";
  document.getElementById("srcPaneFile").style.display = mode === "upload" ? "flex" : "none";
}

async function loadRecentJobs() {
  const el = document.getElementById("recentJobs");
  try {
    const res = await fetch("/api/jobs").then((r) => r.json());
    if (!res.jobs.length) {
      el.innerHTML = '<div class="val-hint">아직 분석한 설교가 없습니다.</div>';
      return;
    }
    el.innerHTML = "";
    res.jobs.forEach((j) => {
      const row = document.createElement("div");
      row.className = "job-item";
      row.innerHTML = `
        <div class="job-item-info">
          <div class="job-item-title">${escapeHtml(j.video_title)}</div>
          <div class="job-item-meta">${escapeHtml(j.church_name)} ${escapeHtml(j.pastor_name)} · ${escapeHtml(j.clip_count)}구간 · ${escapeHtml(j.size_mb)}MB</div>
        </div>
        <div style="display:flex; gap:4px; flex-shrink:0;">
          <button class="btn btn-xs" type="button">열기</button>
          <button class="btn btn-xs" type="button" title="기존 녹취록으로 새 5구간 재추천">AI재추천</button>
          <button class="btn btn-xs btn-danger" type="button" title="작업·원본영상 삭제">삭제</button>
        </div>`;
      const [openBtn, reBtn, delBtn] = row.querySelectorAll("button");
      openBtn.onclick = () => openJob(j.job_id);
      reBtn.onclick = () => reanalyzeJob(j.job_id);
      delBtn.onclick = () => deleteJobItem(j.job_id, j.video_title);
      el.appendChild(row);
    });
  } catch {
    el.innerHTML = '<div class="val-hint">목록을 불러오지 못했습니다.</div>';
  }
}

async function startAnalyze() {
  const btn = document.getElementById("analyzeBtn");
  const box = document.getElementById("analyzeProg");
  const taskId = makeTaskId("an");
  btn.disabled = true; box.style.display = "block";
  document.getElementById("anStage").textContent = "요청 중...";
  document.getElementById("anPct").textContent = "1%";
  document.getElementById("anFill").style.width = "2%";
  document.getElementById("anMsg").textContent = "작업을 시작합니다.";

  try {
    let res;
    if (sourceMode === "upload") {
      const fileInput = document.getElementById("localVideoFile");
      if (!fileInput.files.length) { btn.disabled = false; return showToast("업로드할 영상 파일을 선택해 주세요.", true); }
      const fd = new FormData();
      fd.append("file", fileInput.files[0]);
      fd.append("church_name", document.getElementById("churchName").value.trim());
      fd.append("pastor_name", document.getElementById("pastorName").value.trim());
      fd.append("min_sec", document.getElementById("minSec").value);
      fd.append("max_sec", document.getElementById("maxSec").value);
      fd.append("task_id", taskId);
      res = await fetch("/api/upload-video", { method: "POST", body: fd });
    } else {
      const url = document.getElementById("ytUrl").value.trim();
      if (!url) { btn.disabled = false; return showToast("유튜브 링크를 입력해 주세요.", true); }
      res = await fetch("/api/analyze", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          url,
          church_name: document.getElementById("churchName").value.trim(),
          pastor_name: document.getElementById("pastorName").value.trim(),
          min_sec: Number(document.getElementById("minSec").value),
          max_sec: Number(document.getElementById("maxSec").value),
          reuse_existing: true,
          task_id: taskId,
        }),
      });
    }
    if (!res.ok) throw new Error((await res.json().catch(() => ({}))).detail || "분석 요청 실패");
    pollProgress(
      taskId,
      { stage: "anStage", pct: "anPct", fill: "anFill", msg: "anMsg", eta: "anEta" },
      (data) => { btn.disabled = false; loadJobIntoEditor(data); loadRecentJobs(); showToast("분석 완료!"); },
      (err) => { btn.disabled = false; document.getElementById("anMsg").textContent = "오류: " + err; showToast("분석 실패: " + err, true); },
    );
  } catch (err) {
    btn.disabled = false;
    document.getElementById("anMsg").textContent = "오류: " + err.message;
    showToast(err.message, true);
  }
}

async function openJob(jobId) {
  const data = await fetch(`/api/jobs/${encodeURIComponent(jobId)}`).then((r) => r.json());
  loadJobIntoEditor(data);
  showToast("설교 작업을 불러왔습니다.");
}

async function reanalyzeJob(jobId) {
  const taskId = makeTaskId("ra");
  const box = document.getElementById("analyzeProg");
  box.style.display = "block";
  const res = await fetch(`/api/jobs/${encodeURIComponent(jobId)}/reanalyze`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      min_sec: Number(document.getElementById("minSec").value),
      max_sec: Number(document.getElementById("maxSec").value),
      task_id: taskId,
    }),
  });
  if (!res.ok) return showToast("재추천 요청 실패", true);
  pollProgress(
    taskId,
    { stage: "anStage", pct: "anPct", fill: "anFill", msg: "anMsg", eta: "anEta" },
    (data) => { loadJobIntoEditor(data); loadRecentJobs(); showToast("새 5구간 추천 완료!"); },
    (err) => showToast("재추천 오류: " + err, true),
  );
}

async function deleteJobItem(jobId, title) {
  if (!confirm(`"${title}" 작업과 원본 영상을 삭제할까요? (용량 확보)`)) return;
  await fetch(`/api/jobs/${encodeURIComponent(jobId)}`, { method: "DELETE" });
  if (currentJob?.job_id === jobId) {
    currentJob = null; videoEl.removeAttribute("src"); videoBgEl.removeAttribute("src");
    document.getElementById("currentJobTitle").textContent = "불러온 설교 없음";
  }
  loadRecentJobs();
  showToast("작업이 삭제되었습니다.");
}

function loadJobIntoEditor(job) {
  pausePreviewPlay();
  currentJob = job;
  thumbTimeSec = null;
  document.getElementById("thumbTimeInfo").textContent = "기본 (1.5초)";
  document.getElementById("currentJobTitle").textContent = job.video_title || "설교 영상";

  const srcUrl = `/api/jobs/${encodeURIComponent(job.job_id)}/source`;
  videoEl.src = srcUrl;
  videoBgEl.src = srcUrl;

  document.getElementById("metaDate").value = job.sermon_date || "";
  document.getElementById("metaScripture").value = job.scripture || "";
  document.getElementById("metaSermonTitle").value = job.sermon_title || job.video_title || "";
  document.getElementById("metaChurchPastor").value = [job.church_name, job.pastor_name].filter(Boolean).join(" · ");
  composeFooter();

  const list = document.getElementById("clipList");
  list.innerHTML = "";
  (job.clips || []).forEach((c, idx) => {
    const card = document.createElement("div");
    card.className = "clip-card";
    card.id = `clip-card-${idx}`;
    card.innerHTML = `
      <div class="c-top">
        <span>추천 #${idx + 1} · ${fmtTime(c.start)} ~ ${fmtTime(c.end)}</span>
        <strong>${Math.round(c.end - c.start)}초</strong>
      </div>
      <div class="c-ttl">${escapeHtml((c.title || "").replace(/\{[^}]+\}/g, "").replace(/\n/g, " "))}</div>
      <div class="c-rsn">${escapeHtml(c.badge || "")}${c.reason ? " · " + escapeHtml(c.reason) : ""}</div>`;
    card.onclick = () => selectClip(idx);
    list.appendChild(card);
  });
  if ((job.clips || []).length) selectClip(0);
}

function composeFooter() {
  const date = document.getElementById("metaDate").value.trim();
  const scr = document.getElementById("metaScripture").value.trim();
  const ttl = document.getElementById("metaSermonTitle").value.trim();
  const cp = document.getElementById("metaChurchPastor").value.trim();
  const line1 = [date, ttl, scr ? `(${scr})` : ""].filter(Boolean).join(" ");
  state.footerText = [line1, cp].filter(Boolean).join("\n");
  syncInputsFromState();
  renderCanvas();
  saveDraftState();
}

function selectClip(idx) {
  pausePreviewPlay();
  document.querySelectorAll(".clip-card").forEach((el) => el.classList.remove("active"));
  document.getElementById(`clip-card-${idx}`)?.classList.add("active");
  const c = currentJob.clips[idx];
  state.clipStart = Number(c.start);
  state.clipEnd = Number(c.end);
  if (state.layout === "split" && currentJob.scripture) {
    state.badgeText = currentJob.scripture;
  } else {
    state.badgeText = c.badge || "";
  }
  state.mainTitle = c.title || "";
  currentSubs = JSON.parse(JSON.stringify(c.subtitles || []));
  activeSubIdx = 0;
  if (!currentSubs.length) syncSubtitlesFromRange();
  else renderSubEditor();

  syncInputsFromState();
  if (videoEl.readyState >= 1) seekToSec(state.clipStart);
  else videoEl.addEventListener("loadedmetadata", () => seekToSec(state.clipStart), { once: true });
  renderCanvas();
  saveDraftState();
  commitHistory();
}

function nudgeTime(key, delta) {
  state[key] = Math.max(0, Number((Number(state[key] || 0) + delta).toFixed(1)));
  syncInputsFromState();
  if (key === "clipStart") seekToSec(state.clipStart);
  saveDraftState();
  commitHistory();
}

function syncSubtitlesFromRange() {
  if (!currentJob) return showToast("불러온 설교가 없습니다.", true);
  const s = Number(state.clipStart), e = Number(state.clipEnd);
  currentSubs = (currentJob.segments || [])
    .filter((seg) => seg.end > s && seg.start < e)
    .map((seg) => ({ start: seg.start, end: seg.end, text: seg.text }));
  activeSubIdx = 0;
  renderSubEditor();
  renderCanvas();
  commitHistory();
  showToast(`교정 유지된 자막 ${currentSubs.length}줄을 불러왔습니다.`);
}

async function autoSplitSubtitles() {
  if (!currentSubs.length) return;
  try {
    const res = await fetch("/api/resplit-subtitles", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        max_chars: Number(state.capMaxChars || 18),
        max_lines: state.layout === "split" ? 1 : 2,
        subtitles: currentSubs,
      }),
    }).then((r) => r.json());
    currentSubs = res.subtitles || currentSubs;
    activeSubIdx = 0;
    renderSubEditor();
    renderCanvas();
    commitHistory();
    showToast(`${currentSubs.length}줄로 깔끔하게 분할되었습니다!`);
  } catch {
    showToast("자동 분할 실패", true);
  }
}

function renderSubEditor() {
  const box = document.getElementById("subEditor");
  box.innerHTML = "";
  currentSubs.forEach((sub, i) => {
    const row = document.createElement("div");
    row.className = "sub-row";
    row.id = `sub-row-${i}`;
    row.innerHTML = `
      <input type="number" step="0.1" value="${escapeHtml(sub.start)}" />
      <input type="number" step="0.1" value="${escapeHtml(sub.end)}" />
      <input type="text" value="${escapeHtml(sub.text)}" />
      <button class="btn btn-xs" type="button" title="이 시점으로 이동">▶</button>
      <button class="btn btn-xs" type="button" title="두 줄로 나누기">✂</button>
      <button class="btn btn-xs btn-danger" type="button" title="삭제">✕</button>`;
    const [inS, inE, inT] = row.querySelectorAll("input");
    const [btnGo, btnSplit, btnDel] = row.querySelectorAll("button");
    inS.onchange = () => { currentSubs[i].start = Number(inS.value); commitHistory(); };
    inE.onchange = () => { currentSubs[i].end = Number(inE.value); commitHistory(); };
    inT.onfocus = () => { activeSubIdx = i; renderCanvas(); };
    inT.oninput = () => { activeSubIdx = i; currentSubs[i].text = inT.value; renderCanvas(); scheduleHistory(400); };
    btnGo.onclick = () => { activeSubIdx = i; seekToSec(sub.start); };
    btnSplit.onclick = () => {
      const txt = currentSubs[i].text.trim();
      const words = txt.split(/\s+/);
      if (words.length < 2) return;
      const mid = Math.ceil(words.length / 2);
      const tMid = Number(((Number(sub.start) + Number(sub.end)) / 2).toFixed(2));
      currentSubs.splice(i, 1,
        { start: sub.start, end: tMid, text: words.slice(0, mid).join(" ") },
        { start: tMid, end: sub.end, text: words.slice(mid).join(" ") },
      );
      renderSubEditor(); renderCanvas(); commitHistory();
    };
    btnDel.onclick = () => { currentSubs.splice(i, 1); activeSubIdx = Math.max(0, i - 1); renderSubEditor(); renderCanvas(); commitHistory(); };
    box.appendChild(row);
  });
}

function highlightCurrentSubRow(t) {
  currentSubs.forEach((s, i) => {
    const row = document.getElementById(`sub-row-${i}`);
    if (row) row.classList.toggle("playing", t >= s.start && t <= s.end);
  });
}

function addSubRow() {
  const lastEnd = currentSubs.length ? Number(currentSubs[currentSubs.length - 1].end) : Number(state.clipStart || 0);
  currentSubs.push({ start: lastEnd, end: Number((lastEnd + 3).toFixed(1)), text: "새 자막 입력" });
  activeSubIdx = currentSubs.length - 1;
  renderSubEditor(); renderCanvas(); commitHistory();
}

// ---------- Render MP4 ----------
async function renderVideo() {
  if (!currentJob) return showToast("먼저 1번 탭에서 설교 영상을 분석하거나 불러와 주세요.", true);
  pausePreviewPlay();
  stopBgmAudition();
  const btn = document.getElementById("renderBtn");
  const box = document.getElementById("renderProg");
  btn.disabled = true; box.style.display = "block";
  document.getElementById("rdStage").textContent = "오버레이 생성 중...";
  document.getElementById("rdPct").textContent = "2%";
  document.getElementById("rdFill").style.width = "2%";
  document.getElementById("rdMsg").textContent = "1080×1920 투명 PNG 오버레이 추출 중...";

  const taskId = makeTaskId("rd");
  try {
    const overlayPng = exportOverlayPngDataUrl();
    const outroPng = state.outroEnabled ? exportOutroPngDataUrl() : null;
    const res = await fetch("/api/render", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        job_id: currentJob.job_id,
        start: Number(state.clipStart),
        end: Number(state.clipEnd),
        overlay_png: overlayPng,
        outro_png: outroPng,
        badge: state.badgeText,
        title: state.mainTitle,
        footer: state.footerText,
        layout: state.layout,
        video_zoom: Number(state.videoZoom),
        video_pan_x: Number(state.videoPanX),
        video_pan_y: Number(state.videoPanY),
        video_brightness: Number(state.videoBrightness),
        video_contrast: Number(state.videoContrast),
        video_saturation: Number(state.videoSaturation),
        blur_strength: Number(state.blurStrength),
        split_top_pct: Number(state.splitTopPct),
        split_bottom_pct: Number(state.splitBottomPct),
        split_top_color: state.splitTopColor,
        split_bottom_color: state.splitBottomColor,
        encoder: document.getElementById("encoder").value,
        quality: document.getElementById("quality").value,
        cap_on: !!state.capOn,
        font_name: state.capFont,
        sub_size: Number(state.capSize),
        sub_color: state.capColor,
        sub_outline_color: state.capStrokeColor,
        sub_outline_width: Number(state.capStrokeW),
        sub_shadow: Number(state.capShadow),
        sub_bold: !!state.capBold,
        sub_italic: !!state.capItalic,
        sub_pos_y: Number(((Number(state.capY) || 1515) / 1920) * 100),
        sub_bg_mode: state.subBgMode,
        sub_bg_color: state.capBoxColor,
        sub_bg_opacity: Number(state.capBoxAlpha),
        sub_band_height: Number(state.subBandH),
        sub_max_chars: Number(state.capMaxChars),
        bgm_file: state.bgmFile || null,
        bgm_volume: Number(state.bgmVolume) / 100,
        bgm_ducking: !!state.bgmDucking,
        bgm_fade_in: Number(state.bgmFadeIn),
        voice_loudnorm: !!state.voiceLoudnorm,
        fade_out: !!state.fadeOut,
        fade_out_sec: Number(state.fadeOutSec),
        outro_enabled: !!state.outroEnabled,
        outro_duration: Number(state.outroDuration),
        outro_style: state.outroStyle || "solid",
        outro_transition: state.outroTransition || "fade",
        thumb_time_sec: thumbTimeSec,
        thumb_clean_no_sub: !!state.thumbCleanNoSub,
        subtitles: currentSubs,
        task_id: taskId,
      }),
    });
    if (!res.ok) throw new Error((await res.json().catch(() => ({}))).detail || "렌더링 요청 실패");
    pollProgress(
      taskId,
      { stage: "rdStage", pct: "rdPct", fill: "rdFill", msg: "rdMsg", eta: "rdEta" },
      (data) => {
        btn.disabled = false;
        const msgEl = document.getElementById("rdMsg");
        msgEl.innerHTML = "";
        const okTxt = document.createTextNode(`완료 (${data.size_mb}MB)! `);
        const dlMp4 = document.createElement("a");
        dlMp4.href = data.url; dlMp4.download = data.filename; dlMp4.textContent = "MP4 다운로드";
        msgEl.appendChild(okTxt); msgEl.appendChild(dlMp4);
        if (data.thumb_url) {
          msgEl.appendChild(document.createTextNode(" · "));
          const dlImg = document.createElement("a");
          dlImg.href = data.thumb_url; dlImg.download = ""; dlImg.textContent = "썸네일 JPG";
          msgEl.appendChild(dlImg);
        }
        showToast("MP4 숏츠 제작이 완료되었습니다!");
      },
      (err) => {
        btn.disabled = false;
        document.getElementById("rdMsg").textContent = "오류: " + err;
        showToast("렌더링 오류: " + err, true);
      },
    );
  } catch (err) {
    btn.disabled = false;
    document.getElementById("rdMsg").textContent = "오류: " + err.message;
  }
}

// ---------- Output Library Modal ----------
function openLibraryModal() { document.getElementById("libraryModal").classList.add("open"); loadOutputs(); }
function closeLibraryModal() { document.getElementById("libraryModal").classList.remove("open"); }

async function loadOutputs() {
  const grid = document.getElementById("outputGrid");
  const res = await fetch("/api/outputs").then((r) => r.json());
  if (!res.outputs.length) {
    grid.innerHTML = '<div class="val-hint">아직 제작된 숏츠가 없습니다.</div>';
    return;
  }
  grid.innerHTML = "";
  res.outputs.forEach((o) => {
    const card = document.createElement("div");
    card.className = "out-card";
    const vid = document.createElement("video");
    vid.src = `/api/outputs/${encodeURIComponent(o.filename)}`;
    if (o.thumb_url) vid.poster = o.thumb_url;
    vid.controls = true;
    const bar = document.createElement("div");
    bar.style.cssText = "display:flex; justify-content:space-between; align-items:center; gap:6px;";
    const sz = document.createElement("span");
    sz.className = "val-hint"; sz.textContent = `${o.size_mb} MB`;
    const acts = document.createElement("div");
    acts.style.cssText = "display:flex; gap:4px;";
    if (o.thumb_url) {
      const th = document.createElement("a");
      th.className = "btn btn-xs"; th.href = o.thumb_url; th.download = ""; th.textContent = "JPG";
      acts.appendChild(th);
    }
    const dl = document.createElement("a");
    dl.className = "btn btn-xs btn-emerald"; dl.href = `/api/outputs/${encodeURIComponent(o.filename)}`; dl.download = o.filename; dl.textContent = "MP4";
    const del = document.createElement("button");
    del.className = "btn btn-xs btn-danger"; del.textContent = "삭제";
    del.onclick = async () => {
      if (!confirm(`${o.filename} 파일을 삭제할까요?`)) return;
      await fetch(`/api/outputs/${encodeURIComponent(o.filename)}`, { method: "DELETE" });
      loadOutputs();
    };
    acts.appendChild(dl); acts.appendChild(del);
    bar.appendChild(sz); bar.appendChild(acts);
    card.appendChild(vid); card.appendChild(bar);
    grid.appendChild(card);
  });
}

// ---------- Settings & Beginner API Key Wizard ----------
async function openSettingsModal() {
  document.getElementById("settingsModal").classList.add("open");
  try {
    const cfg = await fetch("/api/config").then((r) => r.json());
    document.getElementById("cfgGeminiMasked").textContent = cfg.has_gemini_key ? `현재 저장됨: ${cfg.gemini_key_masked}` : "아직 등록된 Gemini 키가 없습니다.";
    document.getElementById("cfgGroqMasked").textContent = cfg.has_groq_key ? `현재 저장됨: ${cfg.groq_key_masked}` : "아직 등록되지 않음 (간편 1키 모드에서는 비워두세요)";
    document.getElementById("cfgSttEngine").value = cfg.stt_engine || "auto";
    document.getElementById("cfgGeminiModel").value = cfg.gemini_model || "gemini-3.5-flash-lite";
    document.getElementById("cfgThinkingLevel").value = cfg.gemini_thinking_level || "LOW";
    document.getElementById("cfgDefaultChurch").value = cfg.default_church_name || "";
    document.getElementById("cfgDefaultPastor").value = cfg.default_pastor_name || "";
    document.getElementById("cfgPathHint").textContent = `설정 저장 위치 (업데이트 시 영구 보존): ${cfg.config_path}`;
    selectKeyMode(cfg.has_groq_key || cfg.stt_engine === "groq" ? "groq" : "gemini", false);
  } catch {}
  loadSystemInfo();
}

function closeSettingsModal() { document.getElementById("settingsModal").classList.remove("open"); }

function selectKeyMode(mode, updateSelect = true) {
  document.getElementById("modeCard1Key").classList.toggle("active", mode === "gemini");
  document.getElementById("modeCard2Key").classList.toggle("active", mode === "groq");
  document.getElementById("groqKeyCard").style.opacity = mode === "groq" ? "1" : "0.78";
  if (updateSelect) {
    document.getElementById("cfgSttEngine").value = mode === "groq" ? "groq" : "gemini";
  }
}

async function saveSettingsConfig() {
  const payload = {
    stt_engine: document.getElementById("cfgSttEngine").value,
    gemini_model: document.getElementById("cfgGeminiModel").value,
    gemini_thinking_level: document.getElementById("cfgThinkingLevel").value,
    default_church_name: document.getElementById("cfgDefaultChurch").value.trim(),
    default_pastor_name: document.getElementById("cfgDefaultPastor").value.trim(),
  };
  const gVal = document.getElementById("cfgGeminiKey").value.trim();
  const qVal = document.getElementById("cfgGroqKey").value.trim();
  if (gVal) payload.gemini_api_key = gVal;
  if (qVal) payload.groq_api_key = qVal;

  const res = await fetch("/api/config", {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload),
  });
  if (!res.ok) return showToast("설정 저장 실패", true);
  const cfg = await res.json();
  document.getElementById("cfgGeminiKey").value = "";
  document.getElementById("cfgGroqKey").value = "";
  document.getElementById("cfgGeminiMasked").textContent = cfg.has_gemini_key ? `현재 저장됨: ${cfg.gemini_key_masked}` : "아직 등록되지 않음";
  document.getElementById("cfgGroqMasked").textContent = cfg.has_groq_key ? `현재 저장됨: ${cfg.groq_key_masked}` : "미등록 (선택)";
  if (cfg.default_church_name && !document.getElementById("churchName").value) document.getElementById("churchName").value = cfg.default_church_name;
  if (cfg.default_pastor_name && !document.getElementById("pastorName").value) document.getElementById("pastorName").value = cfg.default_pastor_name;
  await loadSystemInfo();
  showToast("설정이 저장되었습니다!");
}

async function runKeyTest() {
  const gRes = document.getElementById("cfgGeminiTestRes");
  const qRes = document.getElementById("cfgGroqTestRes");
  gRes.className = "key-status"; gRes.style.display = "block"; gRes.textContent = "연결 확인 중...";
  qRes.className = "key-status"; qRes.style.display = "block"; qRes.textContent = "연결 확인 중...";
  const res = await fetch("/api/test-keys", {
    method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      gemini_api_key: document.getElementById("cfgGeminiKey").value.trim(),
      groq_api_key: document.getElementById("cfgGroqKey").value.trim(),
    }),
  }).then((r) => r.json());
  gRes.className = "key-status " + (res.gemini.ok ? "ok" : "err");
  gRes.textContent = res.gemini.message;
  qRes.className = "key-status " + (res.groq.ok ? "ok" : (res.groq.tested ? "err" : ""));
  qRes.style.display = "block";
  qRes.textContent = res.groq.message;
}

function renderEngineList(engines) {
  if (!engines) return;
  const el = document.getElementById("engineStatusList");
  el.innerHTML = "";
  ["ffmpeg", "yt_dlp", "deno", "faster_whisper"].forEach((key) => {
    const info = engines[key];
    if (!info) return;
    const row = document.createElement("div");
    row.className = "engine-row";
    const dotCls = info.available ? "ok" : (info.required ? "missing" : "opt");
    row.innerHTML = `
      <div>
        <div style="font-size:12.5px; font-weight:700;"><span class="engine-dot ${dotCls}"></span>${escapeHtml(info.label)}</div>
        <div class="val-hint">${info.available ? escapeHtml(info.version || info.path || "사용 가능") : (info.required ? "미설치 (필수)" : "미설치 (선택)")}</div>
      </div>`;
    const acts = document.createElement("div");
    acts.style.cssText = "display:flex; gap:6px;";
    if (key === "yt_dlp") {
      const btnU = document.createElement("button");
      btnU.className = "btn btn-xs"; btnU.textContent = "↻ 최신 업데이트";
      btnU.onclick = async () => {
        showToast("yt-dlp 업데이트 중...");
        const r = await fetch("/api/engines/update-ytdlp", { method: "POST" }).then((x) => x.json());
        showToast(r.ok ? "yt-dlp 업데이트 완료!" : "업데이트 실패", !r.ok);
        loadSystemInfo();
      };
      acts.appendChild(btnU);
    }
    if (key !== "faster_whisper" && !info.available) {
      const btnI = document.createElement("button");
      btnI.className = "btn btn-xs btn-emerald"; btnI.textContent = "원클릭 설치";
      btnI.onclick = () => installEngine(key);
      acts.appendChild(btnI);
    }
    row.appendChild(acts);
    el.appendChild(row);
  });

  // Font pack row
  const fInfo = engines.fonts;
  if (fInfo) {
    const row = document.createElement("div");
    row.className = "engine-row";
    row.innerHTML = `
      <div>
        <div style="font-size:12.5px; font-weight:700;"><span class="engine-dot ${fInfo.available ? "ok" : "opt"}"></span>${escapeHtml(fInfo.label)}</div>
        <div class="val-hint">${fInfo.available ? `${escapeHtml(fInfo.count)}개 폰트 설치됨` : "설치하면 자막에도 Pretendard가 동일 적용됩니다."}</div>
      </div>`;
    const btnF = document.createElement("button");
    btnF.className = "btn btn-xs btn-emerald"; btnF.textContent = fInfo.available ? "다시 받기" : "무료 폰트팩 설치";
    btnF.onclick = installFontPack;
    row.appendChild(btnF);
    el.appendChild(row);
  }
}

async function installEngine(engine) {
  const box = document.getElementById("engineProg");
  box.style.display = "block";
  const res = await fetch("/api/engines/install", {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ engine }),
  }).then((r) => r.json());
  pollProgress(
    res.task_id,
    { stage: "engStage", pct: "engPct", fill: "engFill", msg: "engMsg" },
    () => { showToast(`${engine} 설치 완료!`); loadSystemInfo(); },
    (err) => showToast(`설치 실패: ${err}`, true),
  );
}

async function installFontPack() {
  const box = document.getElementById("engineProg");
  box.style.display = "block";
  const res = await fetch("/api/fonts/install", { method: "POST" }).then((r) => r.json());
  pollProgress(
    res.task_id,
    { stage: "engStage", pct: "engPct", fill: "engFill", msg: "engMsg" },
    () => { showToast("한글 무료 폰트팩 설치 완료!"); loadSystemInfo(); },
    (err) => showToast(`폰트 설치 실패: ${err}`, true),
  );
}

async function openAppFolder(folder) {
  const r = await fetch("/api/open-folder", {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ folder }),
  }).then((x) => x.json());
  if (!r.ok) showToast(r.path, true);
}

// ---------- In-App Program Updater ----------
async function openUpdateTab() {
  await openSettingsModal();
  document.querySelectorAll(".modal-tab-btn").forEach((b) => b.classList.toggle("active", b.dataset.mtab === "mtab-update"));
  document.querySelectorAll(".modal-tab-pane").forEach((p) => p.classList.toggle("active", p.id === "mtab-update"));
  if (!latestUpdateInfo) checkAppUpdate(false);
}

async function checkAppUpdate(silent = false) {
  const btn = document.getElementById("updCheckBtn");
  const statusBox = document.getElementById("updStatusBox");
  const installBtn = document.getElementById("updInstallBtn");
  const notesCard = document.getElementById("updNotesCard");
  const notesBox = document.getElementById("updNotesBox");
  const notesTitle = document.getElementById("updNotesTitle");
  const relLink = document.getElementById("updReleaseLink");
  const topBtn = document.getElementById("updateBtn");

  if (!silent && btn) { btn.disabled = true; btn.textContent = "확인 중..."; }
  if (!silent && statusBox) statusBox.textContent = "공식 GitHub Releases에서 최신 버전을 확인하는 중...";

  try {
    const res = await fetch("/api/update/check").then((r) => r.json());
    latestUpdateInfo = res;
    if (res.current_version) {
      const ub = document.getElementById("updCurrentVerBadge");
      if (ub) ub.textContent = `현재 v${res.current_version}`;
    }
    if (relLink && res.release_url) relLink.href = res.release_url;

    if (res.update_available) {
      if (topBtn) {
        topBtn.classList.add("has-update");
        topBtn.textContent = `🔄 v${res.latest_version} 업데이트`;
      }
      if (statusBox) {
        const sizeInfo = res.asset_size_mb ? ` (${res.asset_size_mb} MB)` : "";
        const assetInfo = res.asset_name ? ` · 설치 파일: ${escapeHtml(res.asset_name)}${sizeInfo}` : "";
        statusBox.innerHTML = `<strong style="color:#6ee7b7;">🎉 새 버전 v${escapeHtml(res.latest_version)} 출시!</strong>${assetInfo}`;
      }
      if (installBtn) {
        if (res.asset_url && res.asset_name) {
          installBtn.style.display = "inline-flex";
          installBtn.disabled = false;
          installBtn.textContent = res.platform === "Darwin" ? "⬇ DMG 자동 다운로드 및 열기" : "⬇ 자동 다운로드 및 설치";
        } else {
          installBtn.style.display = "none";
        }
      }
      if (notesCard && notesBox && res.release_notes) {
        notesCard.style.display = "flex";
        if (notesTitle) notesTitle.textContent = `v${res.latest_version} 변경 사항`;
        notesBox.textContent = res.release_notes;
      }
      if (!silent) showToast(`새 버전 v${res.latest_version}을 사용할 수 있습니다!`);
    } else {
      if (topBtn) {
        topBtn.classList.remove("has-update");
        topBtn.textContent = "🔄 업데이트";
      }
      if (installBtn) installBtn.style.display = "none";
      if (statusBox) {
        statusBox.innerHTML = res.ok
          ? `<span style="color:#6ee7b7;">✓ ${escapeHtml(res.message || "최신 버전을 사용 중입니다.")}</span>`
          : `<span style="color:#fbbf24;">${escapeHtml(res.message || "업데이트 확인 실패")}</span>`;
      }
      if (notesCard) notesCard.style.display = "none";
      if (!silent && res.ok) showToast("현재 최신 버전을 사용 중입니다!");
    }
  } catch {
    if (!silent && statusBox) statusBox.textContent = "업데이트 확인 요청에 실패했습니다 (인터넷 연결을 확인해 주세요).";
  } finally {
    if (!silent && btn) { btn.disabled = false; btn.textContent = "🔍 지금 업데이트 확인"; }
  }
}

async function installAppUpdate() {
  if (!latestUpdateInfo || !latestUpdateInfo.asset_url || !latestUpdateInfo.asset_name) {
    return showToast("자동 설치 가능한 파일이 없습니다. GitHub 릴리즈 페이지를 열어주세요.", true);
  }
  const btn = document.getElementById("updInstallBtn");
  const box = document.getElementById("updateProg");
  btn.disabled = true;
  box.style.display = "block";
  document.getElementById("updStage").textContent = "다운로드 준비";
  document.getElementById("updPct").textContent = "2%";
  document.getElementById("updFill").style.width = "2%";
  document.getElementById("updMsg").textContent = `${latestUpdateInfo.asset_name} 연결 중...`;

  try {
    const res = await fetch("/api/update/install", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        asset_url: latestUpdateInfo.asset_url,
        asset_name: latestUpdateInfo.asset_name,
      }),
    }).then((r) => r.json());
    pollProgress(
      res.task_id,
      { stage: "updStage", pct: "updPct", fill: "updFill", msg: "updMsg" },
      (data) => {
        btn.disabled = false;
        showToast(data?.message || "업데이트 파일 준비 완료!");
        const sb = document.getElementById("updStatusBox");
        if (sb && data?.message) sb.innerHTML = `<strong style="color:#6ee7b7;">${escapeHtml(data.message)}</strong>`;
      },
      (err) => {
        btn.disabled = false;
        document.getElementById("updMsg").textContent = "오류: " + err;
        showToast("업데이트 다운로드 실패: " + err, true);
      },
    );
  } catch (err) {
    btn.disabled = false;
    showToast("업데이트 요청 실패: " + err.message, true);
  }
}

// ---------- Init ----------
async function init() {
  bindControls();
  refreshMyPresetsDropdown();
  syncInputsFromState();
  applyVideoStyle();
  renderSubEditor();
  loadLogoImageFromState();
  loadFontsAndRender();
  commitHistory();

  await Promise.all([loadBgmList(), loadLogos(), loadRecentJobs(), loadSystemInfo()]);

  // Populate saved default church/pastor names
  try {
    const cfg = await fetch("/api/config").then((r) => r.json());
    if (cfg.default_church_name) document.getElementById("churchName").value = cfg.default_church_name;
    if (cfg.default_pastor_name) document.getElementById("pastorName").value = cfg.default_pastor_name;
  } catch {}
  syncInputsFromState();
  updateBgmAudioSource();
  loadFontsAndRender();

  // Quietly check GitHub Releases for newer version without blocking startup
  setTimeout(() => checkAppUpdate(true), 1500);
}

init();
