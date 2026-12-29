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

// 5 Worship / Praise Shorts Presets
const WORSHIP_PRESETS = {
  worshipLyricCinema: {
    activePreset: "worshipLyricCinema",
    layout: "crop",
    vignetteOn: true, vignetteColor: "#09080f", vigTop: 58, vigBottom: 78,
    frameOn: false, frameColor: "#ddd6fe", frameAlpha: 30,
    videoZoom: 100, videoPanX: 0, videoPanY: 0, videoBrightness: -0.06, videoContrast: 1.06, videoSaturation: 0.96,
    badgeOn: true, badgeStyle: "pill", badgeAlign: "center", badgeBg: "#4c1d95", badgeColor: "#fef08a", badgeSize: 32, badgeRadius: 16, badgeX: 540, badgeY: 230,
    titleOn: true, titleFont: "Noto Serif KR", titleWeight: "700", titleSize: 78, lineHeight: 1.22, letterSpacing: -1, titleAlign: "center",
    titleColor: "#f8fafc", accentColor: "#fde68a", hlColor: "#7c3aed",
    titleStrokeOn: false, titleStrokeW: 4, titleStrokeColor: "#000000", titleShadowOn: true, titleShadowBlur: 20, titleShadowAlpha: 78, titleGlowOn: false, titleGlowColor: "#c4b5fd", titleGlowBlur: 22,
    titleY: 310,
    capOn: true, capFont: "Noto Serif KR", capSize: 58, capMaxChars: 16, capColor: "#fef9e7", capStrokeColor: "#09080f", capStrokeW: 3.5, capShadow: 2.5, capBold: true, capItalic: false,
    subBgMode: "none", capBoxColor: "#141022", capBoxAlpha: 68, subBandH: 200, capY: 1380,
    footerOn: true, footerSize: 28, footerColor: "#e2e8f0", footerY: 1715,
    bgmFile: "", bgmVolume: 0,
  },
  worshipStageGlow: {
    activePreset: "worshipStageGlow",
    layout: "crop",
    vignetteOn: true, vignetteColor: "#0b0718", vigTop: 64, vigBottom: 74,
    frameOn: false, frameColor: "#f3c84b", frameAlpha: 32,
    videoZoom: 104, videoPanX: 0, videoPanY: 0, videoBrightness: -0.05, videoContrast: 1.10, videoSaturation: 1.08,
    badgeOn: true, badgeStyle: "outline", badgeAlign: "center", badgeBg: "#7c3aed", badgeColor: "#fef08a", badgeSize: 34, badgeRadius: 12, badgeX: 540, badgeY: 228,
    titleOn: true, titleFont: "Paperlogy", titleWeight: "800", titleSize: 90, lineHeight: 1.14, letterSpacing: -2, titleAlign: "center",
    titleColor: "#ffffff", accentColor: "#f3c84b", hlColor: "#7c3aed",
    titleStrokeOn: false, titleStrokeW: 5, titleStrokeColor: "#000000", titleShadowOn: true, titleShadowBlur: 18, titleShadowAlpha: 72, titleGlowOn: true, titleGlowColor: "#f3c84b", titleGlowBlur: 24,
    titleY: 300,
    capOn: true, capFont: "Pretendard", capSize: 54, capMaxChars: 17, capColor: "#ffffff", capStrokeColor: "#1e1b4b", capStrokeW: 0, capShadow: 0, capBold: true, capItalic: false,
    subBgMode: "box", capBoxColor: "#1e1b4b", capBoxAlpha: 64, subBandH: 190, capY: 1410,
    footerOn: true, footerSize: 28, footerColor: "#ddd6fe", footerY: 1720,
    bgmFile: "", bgmVolume: 0,
  },
  worshipAcousticWarm: {
    activePreset: "worshipAcousticWarm",
    layout: "blur", blurStrength: 26,
    vignetteOn: true, vignetteColor: "#17120e", vigTop: 58, vigBottom: 68,
    frameOn: true, frameColor: "#f5deb3", frameAlpha: 34,
    videoZoom: 100, videoPanX: 0, videoPanY: 0, videoBrightness: 0.0, videoContrast: 1.03, videoSaturation: 0.94,
    badgeOn: true, badgeStyle: "pill", badgeAlign: "center", badgeBg: "#6b4f3a", badgeColor: "#fef3c7", badgeSize: 32, badgeRadius: 12, badgeX: 540, badgeY: 270,
    titleOn: true, titleFont: "Gowun Batang", titleWeight: "700", titleSize: 82, lineHeight: 1.24, letterSpacing: -1, titleAlign: "center",
    titleColor: "#fdf6ec", accentColor: "#f6c97a", hlColor: "#78553b",
    titleStrokeOn: false, titleStrokeW: 4, titleStrokeColor: "#17120e", titleShadowOn: true, titleShadowBlur: 18, titleShadowAlpha: 68, titleGlowOn: false,
    titleY: 360,
    capOn: true, capFont: "Gowun Batang", capSize: 52, capMaxChars: 17, capColor: "#fffaf0", capStrokeColor: "#1c130d", capStrokeW: 3, capShadow: 2, capBold: true, capItalic: false,
    subBgMode: "none", capBoxColor: "#241911", capBoxAlpha: 72, subBandH: 200, capY: 1455,
    footerOn: true, footerSize: 28, footerColor: "#e7d5be", footerY: 1720,
    bgmFile: "", bgmVolume: 0,
  },
  worshipMinimalLyric: {
    activePreset: "worshipMinimalLyric",
    layout: "crop",
    vignetteOn: true, vignetteColor: "#0a0c10", vigTop: 34, vigBottom: 70,
    frameOn: false, frameColor: "#ffffff", frameAlpha: 25,
    videoZoom: 100, videoPanX: 0, videoPanY: 0, videoBrightness: -0.02, videoContrast: 1.04, videoSaturation: 0.96,
    badgeOn: false, badgeStyle: "pill", badgeAlign: "center", badgeBg: "#1e293b", badgeColor: "#f8fafc", badgeSize: 30, badgeRadius: 12, badgeX: 540, badgeY: 220,
    titleOn: false, titleFont: "Pretendard", titleWeight: "700", titleSize: 72, lineHeight: 1.18, letterSpacing: -1, titleAlign: "center",
    titleColor: "#f8fafc", accentColor: "#93c5fd", hlColor: "#2563eb",
    titleStrokeOn: false, titleStrokeW: 4, titleStrokeColor: "#000000", titleShadowOn: true, titleShadowBlur: 14, titleShadowAlpha: 60, titleGlowOn: false,
    titleY: 290,
    capOn: true, capFont: "Pretendard", capSize: 60, capMaxChars: 15, capColor: "#ffffff", capStrokeColor: "#000000", capStrokeW: 3.5, capShadow: 2.5, capBold: true, capItalic: false,
    subBgMode: "none", capBoxColor: "#000000", capBoxAlpha: 60, subBandH: 190, capY: 1360,
    footerOn: true, footerSize: 26, footerColor: "#cbd5e1", footerY: 1715,
    bgmFile: "", bgmVolume: 0,
  },
  worshipSplitStage: {
    activePreset: "worshipSplitStage",
    layout: "split",
    splitTopPct: 18, splitBottomPct: 17, splitTopColor: "#161b26", splitBottomColor: "#0f172a",
    splitTextureOn: false, splitDividerOn: true,
    blurStrength: 24, videoZoom: 100, videoPanX: 0, videoPanY: 0, videoBrightness: 0.0, videoContrast: 1.05, videoSaturation: 1.04,
    vignetteOn: false, vignetteColor: "#0f172a", vigTop: 40, vigBottom: 55,
    frameOn: false, frameColor: "#f3c84b", frameAlpha: 45,
    badgeOn: true, badgeStyle: "rect", badgeAlign: "center", badgeBg: "#f3c84b", badgeColor: "#0f172a", badgeSize: 30, badgeRadius: 6, badgeX: 540, badgeY: 88,
    titleOn: true, titleFont: "Paperlogy", titleWeight: "800", titleSize: 78, lineHeight: 1.15, letterSpacing: -2, titleAlign: "center",
    titleColor: "#f8fafc", accentColor: "#f3c84b", hlColor: "#7c3aed",
    titleStrokeOn: false, titleStrokeW: 4, titleStrokeColor: "#000000", titleShadowOn: true, titleShadowBlur: 12, titleShadowAlpha: 48, titleGlowOn: false,
    titleY: 162,
    capOn: true, capFont: "Pretendard", capSize: 52, capMaxChars: 18, capColor: "#fef9e7", capStrokeColor: "#0f172a", capStrokeW: 2.5, capShadow: 1.5, capBold: true, capItalic: false,
    subBgMode: "box", capBoxColor: "#0f172a", capBoxAlpha: 72, subBandH: 180, capY: 1495,
    footerOn: true, footerSize: 28, footerColor: "#e2e8f0", footerY: 1705,
    bgmFile: "", bgmVolume: 0,
  },
};

// 5 Church Event / Performance Shorts Presets
const EVENT_PRESETS = {
  eventChristmasGold: {
    activePreset: "eventChristmasGold",
    layout: "crop",
    vignetteOn: true, vignetteColor: "#280b12", vigTop: 72, vigBottom: 76,
    frameOn: true, frameColor: "#f3c84b", frameAlpha: 68,
    videoZoom: 100, videoPanX: 0, videoPanY: 0, videoBrightness: 0.0, videoContrast: 1.06, videoSaturation: 1.06,
    badgeOn: true, badgeStyle: "pill", badgeAlign: "center", badgeBg: "#9f1239", badgeColor: "#fef08a", badgeSize: 34, badgeRadius: 14, badgeX: 540, badgeY: 235,
    titleOn: true, titleFont: "Paperlogy", titleWeight: "800", titleSize: 94, lineHeight: 1.15, letterSpacing: -2, titleAlign: "center",
    titleColor: "#fffaf0", accentColor: "#f3c84b", hlColor: "#be123c",
    titleStrokeOn: false, titleStrokeW: 5, titleStrokeColor: "#280b12", titleShadowOn: true, titleShadowBlur: 18, titleShadowAlpha: 72, titleGlowOn: true, titleGlowColor: "#f3c84b", titleGlowBlur: 22,
    titleY: 320,
    capOn: true, capFont: "Pretendard", capSize: 52, capMaxChars: 17, capColor: "#ffffff", capStrokeColor: "#280b12", capStrokeW: 3.5, capShadow: 2, capBold: true, capItalic: false,
    subBgMode: "box", capBoxColor: "#3b0a18", capBoxAlpha: 74, subBandH: 200, capY: 1445,
    footerOn: true, footerSize: 30, footerColor: "#fde68a", footerY: 1715,
    bgmFile: "", bgmVolume: 0,
  },
  eventStageWide: {
    activePreset: "eventStageWide",
    layout: "blur", blurStrength: 22,
    vignetteOn: true, vignetteColor: "#111827", vigTop: 62, vigBottom: 68,
    frameOn: true, frameColor: "#fb7185", frameAlpha: 38,
    videoZoom: 100, videoPanX: 0, videoPanY: 0, videoBrightness: 0.01, videoContrast: 1.05, videoSaturation: 1.04,
    badgeOn: true, badgeStyle: "pill", badgeAlign: "center", badgeBg: "#be123c", badgeColor: "#ffffff", badgeSize: 34, badgeRadius: 12, badgeX: 540, badgeY: 270,
    titleOn: true, titleFont: "SUITE", titleWeight: "900", titleSize: 90, lineHeight: 1.16, letterSpacing: -2, titleAlign: "center",
    titleColor: "#ffffff", accentColor: "#fde047", hlColor: "#be123c",
    titleStrokeOn: false, titleStrokeW: 4, titleStrokeColor: "#000000", titleShadowOn: true, titleShadowBlur: 18, titleShadowAlpha: 68, titleGlowOn: false,
    titleY: 360,
    capOn: true, capFont: "Pretendard", capSize: 50, capMaxChars: 18, capColor: "#ffffff", capStrokeColor: "#111827", capStrokeW: 0, capShadow: 0, capBold: true, capItalic: false,
    subBgMode: "box", capBoxColor: "#0f172a", capBoxAlpha: 76, subBandH: 200, capY: 1455,
    footerOn: true, footerSize: 29, footerColor: "#fecdd3", footerY: 1720,
    bgmFile: "", bgmVolume: 0,
  },
  eventFestivalPop: {
    activePreset: "eventFestivalPop",
    layout: "crop",
    vignetteOn: true, vignetteColor: "#0c1222", vigTop: 60, vigBottom: 68,
    frameOn: false, frameColor: "#facc15", frameAlpha: 45,
    videoZoom: 104, videoPanX: 0, videoPanY: 0, videoBrightness: 0.02, videoContrast: 1.08, videoSaturation: 1.12,
    badgeOn: true, badgeStyle: "rect", badgeAlign: "center", badgeBg: "#facc15", badgeColor: "#111827", badgeSize: 36, badgeRadius: 8, badgeX: 540, badgeY: 235,
    titleOn: true, titleFont: "Jua", titleWeight: "700", titleSize: 104, lineHeight: 1.14, letterSpacing: -1, titleAlign: "center",
    titleColor: "#ffffff", accentColor: "#facc15", hlColor: "#fb7185",
    titleStrokeOn: true, titleStrokeW: 8, titleStrokeColor: "#111827", titleShadowOn: true, titleShadowBlur: 14, titleShadowAlpha: 68, titleGlowOn: false,
    titleY: 320,
    capOn: true, capFont: "Pretendard", capSize: 54, capMaxChars: 16, capColor: "#fef08a", capStrokeColor: "#111827", capStrokeW: 4.5, capShadow: 2, capBold: true, capItalic: false,
    subBgMode: "none", capBoxColor: "#111827", capBoxAlpha: 74, subBandH: 200, capY: 1450,
    footerOn: true, footerSize: 30, footerColor: "#f8fafc", footerY: 1720,
    bgmFile: "", bgmVolume: 0,
  },
  eventRecitalClassic: {
    activePreset: "eventRecitalClassic",
    layout: "split",
    splitTopPct: 19, splitBottomPct: 17, splitTopColor: "#f4efe6", splitBottomColor: "#1e293b",
    splitTextureOn: true, splitDividerOn: true,
    blurStrength: 24, videoZoom: 100, videoPanX: 0, videoPanY: 0, videoBrightness: 0.0, videoContrast: 1.03, videoSaturation: 1.0,
    vignetteOn: false, vignetteColor: "#1e293b", vigTop: 40, vigBottom: 55,
    frameOn: false, frameColor: "#d9b978", frameAlpha: 55,
    badgeOn: true, badgeStyle: "pill", badgeAlign: "center", badgeBg: "#1e293b", badgeColor: "#f3c84b", badgeSize: 30, badgeRadius: 12, badgeX: 540, badgeY: 88,
    titleOn: true, titleFont: "MaruBuri", titleWeight: "700", titleSize: 78, lineHeight: 1.18, letterSpacing: -1, titleAlign: "center",
    titleColor: "#1e293b", accentColor: "#9f1239", hlColor: "#f3c84b",
    titleStrokeOn: false, titleStrokeW: 4, titleStrokeColor: "#ffffff", titleShadowOn: false, titleShadowBlur: 8, titleShadowAlpha: 25, titleGlowOn: false,
    titleY: 162,
    capOn: true, capFont: "Noto Serif KR", capSize: 48, capMaxChars: 18, capColor: "#ffffff", capStrokeColor: "#0f172a", capStrokeW: 2.5, capShadow: 1.5, capBold: true, capItalic: false,
    subBgMode: "box", capBoxColor: "#1e293b", capBoxAlpha: 76, subBandH: 180, capY: 1500,
    footerOn: true, footerSize: 28, footerColor: "#e2e8f0", footerY: 1705,
    bgmFile: "", bgmVolume: 0,
  },
  eventHighlightClean: {
    activePreset: "eventHighlightClean",
    layout: "crop",
    vignetteOn: true, vignetteColor: "#090d16", vigTop: 44, vigBottom: 56,
    frameOn: false, frameColor: "#ffffff", frameAlpha: 30,
    videoZoom: 100, videoPanX: 0, videoPanY: 0, videoBrightness: 0.01, videoContrast: 1.04, videoSaturation: 1.04,
    badgeOn: true, badgeStyle: "pill", badgeAlign: "left", badgeBg: "#0f766e", badgeColor: "#ffffff", badgeSize: 32, badgeRadius: 10, badgeX: 56, badgeY: 112,
    titleOn: true, titleFont: "Pretendard", titleWeight: "800", titleSize: 80, lineHeight: 1.16, letterSpacing: -2, titleAlign: "left",
    titleColor: "#ffffff", accentColor: "#5eead4", hlColor: "#0f766e",
    titleStrokeOn: false, titleStrokeW: 4, titleStrokeColor: "#000000", titleShadowOn: true, titleShadowBlur: 16, titleShadowAlpha: 60, titleGlowOn: false,
    titleY: 190,
    capOn: false, capFont: "Pretendard", capSize: 48, capMaxChars: 18, capColor: "#ffffff", capStrokeColor: "#000000", capStrokeW: 3, capShadow: 1.5, capBold: true, capItalic: false,
    subBgMode: "box", capBoxColor: "#0f172a", capBoxAlpha: 72, subBandH: 190, capY: 1470,
    footerOn: true, footerSize: 28, footerColor: "#e2e8f0", footerY: 1720,
    bgmFile: "", bgmVolume: 0,
  },
};

const STUDIO_MODES = {
  sermon: {
    id: "sermon",
    label: "설교",
    storageKey: "sermonShortsV4_draft",
    presets: STYLE_PRESETS,
    presetMeta: [
      { id: "splitCleanHeader", label: "3단 분할 클린 헤더", cls: "split" },
      { id: "coralBadge", label: "코랄 뱃지 클래식", cls: "coral" },
      { id: "roseEditorial", label: "로즈 에디토리얼", cls: "rose" },
      { id: "forestSerif", label: "감성 명조 묵상형", cls: "forest" },
      { id: "navyClassic", label: "딥 네이비 밴드", cls: "" },
      { id: "yellowImpact", label: "옐로우 임팩트", cls: "yellow" },
      { id: "blurCinema", label: "16:9 블러 액자", cls: "" },
      { id: "minimalBroadcast", label: "모던 화이트 미니멀", cls: "" },
    ],
    defaultPreset: "splitCleanHeader",
    defaultSkipAi: false,
    defaultBgmOnFirstLoad: true,
    sampleContent: {
      badgeText: "누가복음 1:46-50",
      mainTitle: "대대에 {c}이르는도다!{/c}",
      footerText: "2026.12.20 주일예배 말씀 · 은혜교회",
      outroText: "함께 예배드립니다\n{c}주님의 이름으로 축복합니다{/c}",
      sampleSubs: [
        { start: 0, end: 4.5, text: "실제 설교 음성이 그대로 자막으로 표시됩니다." },
        { start: 4.5, end: 9.0, text: "3단 분할 클린 헤더 프리셋이 기본 적용되었습니다." },
      ],
    },
    uiLabels: {
      srcCardTitle: "▶ 설교 영상 분석 (원문 그대로 STT + AI 5구간 추천)",
      lblChurchName: "교회명 (하단 표기)",
      lblPastorName: "목사님 성함",
      pastorPlaceholder: "예: 홍길동 목사",
      recentJobsTitle: "📂 최근 분석한 설교 목록",
      clipListTitle: "✨ AI 추천 하이라이트 5구간",
      subTimelineTitle: "📝 원문 자막 타임라인 (수정 즉시 반영)",
      badgeCardTitle: "🏷 상단 소제목 / 성경 본문 (뱃지)",
      badgePlaceholder: "예: 누가복음 1:46-50 · 기다림이 힘든 이유",
      metaCardTitle: "⛪ 하단 설교 정보 표기 (자동 조합 · 줄바꿈 가능)",
      lblMetaDate: "설교 날짜",
      lblMetaScripture: "성경 본문",
      metaScripturePh: "누가복음 1:46-50",
      lblMetaSermonTitle: "원래 설교 제목",
      metaTitlePh: "예: 대대에 이르는도다",
      lblMetaChurchPastor: "교회명 · 설교자",
      metaChurchPh: "예: 은혜교회 · 홍길동 목사",
      capStyleCardTitle: "💬 설교 음성 자막 스타일 (FFmpeg ASS 1:1 매칭)",
      analyzeBtnText: "영상 분석 및 5구간 추천 시작",
    },
  },
  worship: {
    id: "worship",
    label: "찬양",
    storageKey: "sermonShortsV4_draft_worship",
    presets: WORSHIP_PRESETS,
    presetMeta: [
      { id: "worshipLyricCinema", label: "시네마틱 가사형", cls: "purple" },
      { id: "worshipStageGlow", label: "라이브 무대 글로우", cls: "gold" },
      { id: "worshipAcousticWarm", label: "어쿠스틱 16:9 블러", cls: "teal" },
      { id: "worshipMinimalLyric", label: "미니멀 리릭 집중", cls: "" },
      { id: "worshipSplitStage", label: "와이드 무대 3단 분할", cls: "purple" },
    ],
    defaultPreset: "worshipLyricCinema",
    defaultSkipAi: false,
    defaultBgmOnFirstLoad: false,
    sampleContent: {
      badgeText: "주일 2부 찬양 · 경배",
      mainTitle: "주의 은혜가 {c}넘치네{/c}",
      footerText: "은혜로다 · 은혜교회 찬양팀",
      outroText: "함께 찬양으로 고백합니다\n{c}주님께 모든 영광을{/c}",
      sampleSubs: [
        { start: 0, end: 4.5, text: "내가 누려왔던 모든 것들이" },
        { start: 4.5, end: 9.0, text: "내가 지나왔던 모든 시간이" },
      ],
    },
    uiLabels: {
      srcCardTitle: "🎸 찬양·워십 영상 불러오기 (전체 오디오+장면 분석 · 자동 프리셋)",
      lblChurchName: "교회 / 찬양팀명",
      lblPastorName: "인도자 / 보컬 (선택)",
      pastorPlaceholder: "예: 청년부 찬양팀",
      recentJobsTitle: "📂 최근 불러온 찬양·영상 목록",
      clipListTitle: "🎵 구간 선택 / 하이라이트 (전반~피날레)",
      subTimelineTitle: "🎼 가사 자막 타임라인 (일괄 입력 지원)",
      badgeCardTitle: "🏷 상단 곡명 / 예배 태그 (뱃지)",
      badgePlaceholder: "예: 은혜 · 주일오후 찬양예배",
      metaCardTitle: "🎸 하단 곡·찬양팀 정보 표기",
      lblMetaDate: "예배 날짜",
      lblMetaScripture: "곡 제목",
      metaScripturePh: "예: 은혜",
      lblMetaSermonTitle: "예배명 / 부제",
      metaTitlePh: "예: 주일 2부 찬양",
      lblMetaChurchPastor: "교회명 · 찬양팀",
      metaChurchPh: "예: 은혜교회 찬양팀",
      capStyleCardTitle: "🎼 찬양 가사 자막 스타일 (원음 보존 추천)",
      analyzeBtnText: "전체 영상 멀티모달 찬양 하이라이트 분석",
    },
  },
  event: {
    id: "event",
    label: "행사",
    storageKey: "sermonShortsV4_draft_event",
    presets: EVENT_PRESETS,
    presetMeta: [
      { id: "eventChristmasGold", label: "성탄 골드 & 크림슨", cls: "crimson" },
      { id: "eventStageWide", label: "무대 전체 16:9 블러", cls: "gold" },
      { id: "eventFestivalPop", label: "행사·청년부 팝", cls: "yellow" },
      { id: "eventRecitalClassic", label: "클래식 음악회·성가대", cls: "split" },
      { id: "eventHighlightClean", label: "행사 스케치 클린형", cls: "teal" },
    ],
    defaultPreset: "eventChristmasGold",
    defaultSkipAi: false,
    defaultBgmOnFirstLoad: false,
    sampleContent: {
      badgeText: "2026 성탄 감사 발표회",
      mainTitle: "기쁘다 구주 {c}오셨네!{/c}",
      footerText: "2026.12.25 성탄축하발표회 · 은혜교회",
      outroText: "함께 웃고 기뻐한 날\n{c}메리 크리스마스!{/c}",
      sampleSubs: [
        { start: 0, end: 4.0, text: "하늘에는 영광, 땅에는 평화!" },
        { start: 4.0, end: 8.5, text: "모두 함께 축복의 무대를 즐겨주세요" },
      ],
    },
    uiLabels: {
      srcCardTitle: "🎉 행사·공연 영상 불러오기 (전체 무대·에너지 스캔 · 자동 프리셋)",
      lblChurchName: "교회 / 부서명",
      lblPastorName: "출연팀 / 담당 (선택)",
      pastorPlaceholder: "예: 아동부 · 성가대",
      recentJobsTitle: "📂 최근 불러온 행사·영상 목록",
      clipListTitle: "🎬 하이라이트 / 무대 순서 (전반~피날레)",
      subTimelineTitle: "📝 행사 자막 타임라인 (수정 즉시 반영)",
      badgeCardTitle: "🏷 상단 행사명 / 순서 태그 (뱃지)",
      badgePlaceholder: "예: 2026 성탄 발표회 · 유치부 무대",
      metaCardTitle: "🎉 하단 행사 정보 표기",
      lblMetaDate: "행사 날짜",
      lblMetaScripture: "순서 / 프로그램명",
      metaScripturePh: "예: 유치부 워십",
      lblMetaSermonTitle: "행사 제목",
      metaTitlePh: "예: 성탄 감사 발표회",
      lblMetaChurchPastor: "교회명 · 출연팀",
      metaChurchPh: "예: 은혜교회 · 유치부",
      capStyleCardTitle: "💬 행사 자막 스타일 (FFmpeg ASS 1:1 매칭)",
      analyzeBtnText: "전체 무대 멀티모달 하이라이트·프리셋 분석",
    },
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

const STORAGE_MODE_KEY = "sermonShortsV4_studioMode";
const STORAGE_DRAFT_KEY = "sermonShortsV4_draft";
const STORAGE_PRESETS_KEY = "sermonShortsV4_myPresets";

let studioMode = (() => {
  try {
    const saved = localStorage.getItem(STORAGE_MODE_KEY);
    return STUDIO_MODES[saved] ? saved : "sermon";
  } catch { return "sermon"; }
})();

let state = loadDraftState(studioMode);
let currentJob = null;
let currentSubs = JSON.parse(JSON.stringify(STUDIO_MODES[studioMode].sampleContent.sampleSubs));
let timelineWaveform = [];
let timelineActs = [];
let fullVideoDuration = 60;
let timelineZoom = 1;
let timelineViewStart = 0;
let isScoutingOutsideClip = false;
let activeClipIdx = -1;
let activeSubIdx = 0;
let timedOverlays = [];
let selectedOverlayId = null;
let pinOverlayPreview = true;
let mediaFiles = [];
let mediaImgCache = {};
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
  const s = Math.max(0, Math.floor(Number(sec) || 0));
  const hh = Math.floor(s / 3600);
  const mm = Math.floor((s % 3600) / 60);
  const rem = s % 60;
  if (hh > 0) return `${hh}:${String(mm).padStart(2, "0")}:${String(rem).padStart(2, "0")}`;
  return `${String(mm).padStart(2, "0")}:${String(rem).padStart(2, "0")}`;
}

function normalizeMultilineText(text, singleLine = false) {
  if (text === null || text === undefined) return "";
  let s = String(text);
  if (!s) return "";
  // Convert escaped sequences and HTML line breaks into real newlines
  s = s.replace(/\\r\\n/g, "\n").replace(/\\n/g, "\n").replace(/\\r/g, "\n");
  s = s.replace(/\r\n/g, "\n").replace(/\r/g, "\n");
  s = s.replace(/<br\s*\/?>/gi, "\n");
  // Convert standalone or Korean-adjacent "/n" while protecting URLs like https://example.com/news
  s = s.replace(/(?<![A-Za-z0-9_:/])\/n(?![A-Za-z0-9_])/g, "\n");
  if (singleLine) return s.replace(/\s+/g, " ").trim();
  s = s.split("\n").map((ln) => ln.trim()).join("\n");
  s = s.replace(/\n{3,}/g, "\n\n");
  return s.trim();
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
function _buildModeDefaultState(mode) {
  const m = STUDIO_MODES[mode] || STUDIO_MODES.sermon;
  const preset = m.presets[m.defaultPreset] || STYLE_PRESETS.splitCleanHeader;
  return {
    ...DEFAULT_STATE,
    ...preset,
    badgeText: m.sampleContent.badgeText,
    mainTitle: m.sampleContent.mainTitle,
    footerText: m.sampleContent.footerText,
    outroText: m.sampleContent.outroText,
  };
}

function loadDraftState(mode = studioMode) {
  const m = STUDIO_MODES[mode] || STUDIO_MODES.sermon;
  try {
    const raw = localStorage.getItem(m.storageKey);
    if (!raw) return _buildModeDefaultState(mode);
    const parsed = JSON.parse(raw);
    if (parsed && typeof parsed === "object" && parsed.state) {
      return { ..._buildModeDefaultState(mode), ...parsed.state };
    }
    return { ..._buildModeDefaultState(mode), ...parsed };
  } catch {
    return _buildModeDefaultState(mode);
  }
}

function _readMetaFields() {
  return {
    metaDate: document.getElementById("metaDate")?.value || "",
    metaScripture: document.getElementById("metaScripture")?.value || "",
    metaSermonTitle: document.getElementById("metaSermonTitle")?.value || "",
    metaChurchPastor: document.getElementById("metaChurchPastor")?.value || "",
  };
}

function _applyMetaFields(meta = {}) {
  ["metaDate", "metaScripture", "metaSermonTitle", "metaChurchPastor"].forEach((id) => {
    const el = document.getElementById(id);
    if (el) el.value = meta[id] || "";
  });
}

function saveDraftState() {
  const m = STUDIO_MODES[studioMode] || STUDIO_MODES.sermon;
  try {
    localStorage.setItem(STORAGE_MODE_KEY, studioMode);
    localStorage.setItem(m.storageKey, JSON.stringify({
      state,
      currentSubs,
      timedOverlays,
      meta: _readMetaFields(),
      skipAi: !!document.getElementById("skipAiAnalyze")?.checked,
      v43SkipAiMigrated: true,
    }));
  } catch {}
}

function loadModeWorkspace(mode) {
  const m = STUDIO_MODES[mode] || STUDIO_MODES.sermon;
  try {
    const raw = localStorage.getItem(m.storageKey);
    if (!raw) {
      return {
        state: _buildModeDefaultState(mode),
        currentSubs: JSON.parse(JSON.stringify(m.sampleContent.sampleSubs)),
        timedOverlays: [],
        meta: {},
        skipAi: m.defaultSkipAi,
      };
    }
    const parsed = JSON.parse(raw);
    if (parsed && typeof parsed === "object" && parsed.state) {
      return {
        state: { ..._buildModeDefaultState(mode), ...parsed.state },
        currentSubs: Array.isArray(parsed.currentSubs) ? parsed.currentSubs : JSON.parse(JSON.stringify(m.sampleContent.sampleSubs)),
        timedOverlays: Array.isArray(parsed.timedOverlays) ? parsed.timedOverlays : [],
        meta: parsed.meta || {},
        skipAi: (parsed.v43SkipAiMigrated && typeof parsed.skipAi === "boolean") ? parsed.skipAi : m.defaultSkipAi,
      };
    }
    // Backward compatibility with v4.1 flat sermon draft
    return {
      state: { ..._buildModeDefaultState(mode), ...parsed },
      currentSubs: JSON.parse(JSON.stringify(m.sampleContent.sampleSubs)),
      timedOverlays: [],
      meta: {},
      skipAi: m.defaultSkipAi,
    };
  } catch {
    return {
      state: _buildModeDefaultState(mode),
      currentSubs: JSON.parse(JSON.stringify(m.sampleContent.sampleSubs)),
      timedOverlays: [],
      meta: {},
      skipAi: m.defaultSkipAi,
    };
  }
}

function listMyPresets() {
  try { return JSON.parse(localStorage.getItem(STORAGE_PRESETS_KEY) || "[]"); } catch { return []; }
}

function captureSnap() {
  return {
    stateJson: JSON.stringify(state),
    subsJson: JSON.stringify(currentSubs),
    overlaysJson: JSON.stringify(timedOverlays),
  };
}

function snapsEqual(a, b) {
  return a && b && a.stateJson === b.stateJson && a.subsJson === b.subsJson && a.overlaysJson === b.overlaysJson;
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
  state = { ..._buildModeDefaultState(studioMode), ...JSON.parse(snap.stateJson) };
  currentSubs = JSON.parse(snap.subsJson);
  timedOverlays = snap.overlaysJson ? JSON.parse(snap.overlaysJson) : [];
  if (selectedOverlayId && !timedOverlays.some((o) => o.id === selectedOverlayId)) {
    selectedOverlayId = timedOverlays[0]?.id || null;
  }
  syncInputsFromState();
  renderSubEditor();
  renderOverlayList();
  renderOverlayEditor();
  renderTimelineMarkers();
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

function measureRichLineWidth(targetCtx, lineStr, opts) {
  const baseSize = Number(opts.baseSize) || 88;
  const defaultColor = opts.defaultColor || "#ffffff";
  const accentColor = opts.accentColor || state.accentColor;
  const fontFamily = opts.fontFamily || state.titleFont || "Pretendard";
  const fontWeight = opts.fontWeight || state.titleWeight || "800";
  const sp = Number(opts.letterSpacing) || 0;
  const tokens = parseRichLine(lineStr, defaultColor, accentColor);
  let totalW = 0;
  targetCtx.save();
  for (const tk of tokens) {
    const fSize = Math.round(baseSize * tk.scale);
    targetCtx.font = `${fontWeight} ${fSize}px "${fontFamily}", "Noto Sans KR", "Malgun Gothic", sans-serif`;
    const tw = measureTextSp(targetCtx, tk.text, sp);
    const padX = tk.box ? Math.round(fSize * 0.22) : 0;
    const marginX = tk.box ? Math.round(fSize * 0.08) : 0;
    totalW += tw + padX * 2 + marginX * 2;
  }
  targetCtx.restore();
  return totalW;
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

  // 5) Main Rich-Text Title (with literal \n / /n normalization & auto-fit width guard)
  if (state.titleOn && (state.mainTitle || "").trim()) {
    const cleanTitle = normalizeMultilineText(state.mainTitle, false);
    const lines = cleanTitle.split("\n").filter((l) => l.trim() !== "");
    let baseSize = Number(state.titleSize) || 92;
    const maxSafeW = 992;
    const titleMeasureOpts = {
      baseSize,
      defaultColor: state.titleColor || "#ffffff",
      accentColor: state.accentColor,
      fontFamily: state.titleFont || "Pretendard",
      fontWeight: state.titleWeight || "800",
      letterSpacing: state.letterSpacing,
    };
    const widest = lines.reduce((mx, ln) => Math.max(mx, measureRichLineWidth(targetCtx, ln, titleMeasureOpts)), 0);
    if (widest > maxSafeW) {
      const scale = Math.max(0.52, maxSafeW / widest);
      baseSize = Math.max(28, Math.floor(baseSize * scale));
    }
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
    const cleanFooter = normalizeMultilineText(state.footerText, false);
    const lines = cleanFooter.split("\n").filter((l) => l.trim() !== "");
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
  const lines = normalizeMultilineText(state.outroText || "", false).split("\n").filter((x) => x.trim() !== "");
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

// ---------- Timed Overlays (Scripture Cards & Resizable Images) ----------
function ensureMediaImageLoaded(filename) {
  if (!filename) return null;
  if (mediaImgCache[filename]) return mediaImgCache[filename].complete && mediaImgCache[filename].naturalWidth > 0 ? mediaImgCache[filename] : null;
  const img = new Image();
  mediaImgCache[filename] = img;
  img.onload = () => renderCanvas();
  img.onerror = () => { delete mediaImgCache[filename]; renderCanvas(); };
  img.src = `/api/media/${encodeURIComponent(filename)}`;
  return null;
}

function _wrapRichLines(targetCtx, text, maxWidthPx, fontFamily, fontWeight, fontSize, letterSpacing) {
  const rawLines = normalizeMultilineText(text || "", false).split("\n");
  const out = [];
  targetCtx.save();
  targetCtx.font = `${fontWeight} ${fontSize}px "${fontFamily}", "Noto Sans KR", "Malgun Gothic", sans-serif`;
  for (const raw of rawLines) {
    if (!raw.trim()) { out.push(""); continue; }
    // Measure stripped text to avoid splitting inside {tag}...{/tag} pairs
    const plain = raw.replace(/\{[^}]+\}/g, "");
    if (measureTextSp(targetCtx, plain, letterSpacing) <= maxWidthPx) {
      out.push(raw);
      continue;
    }
    const words = raw.split(" ");
    let cur = "";
    for (const w of words) {
      const cand = cur ? `${cur} ${w}` : w;
      const candPlain = cand.replace(/\{[^}]+\}/g, "");
      if (cur && measureTextSp(targetCtx, candPlain, letterSpacing) > maxWidthPx) {
        out.push(cur);
        cur = w;
      } else {
        cur = cand;
      }
    }
    if (cur) out.push(cur);
  }
  targetCtx.restore();
  return out;
}

function _getActiveOverlaysForCanvas() {
  if (showingOutroPreview) return [];
  if (isPlayingPreview && videoEl.src) {
    const t = videoEl.currentTime;
    return timedOverlays
      .filter((ov) => t >= Number(ov.start) && t <= Number(ov.end))
      .map((ov) => {
        const s = Number(ov.start), e = Number(ov.end);
        const dur = Math.max(0.1, e - s);
        const fade = Math.min(Math.max(0, Number(ov.fadeSec ?? 0.25)), dur * 0.4, 1.0);
        let alpha = 1.0;
        if (fade >= 0.05) {
          if (t - s < fade) alpha = Math.max(0, (t - s) / fade);
          else if (e - t < fade) alpha = Math.max(0, (e - t) / fade);
        }
        return { ov, alpha };
      });
  }
  if (pinOverlayPreview && selectedOverlayId) {
    const sel = timedOverlays.find((o) => o.id === selectedOverlayId);
    if (sel) return [{ ov: sel, alpha: 1.0 }];
  }
  const t = videoEl.src ? videoEl.currentTime : Number(state.clipStart || 0);
  return timedOverlays
    .filter((ov) => t >= Number(ov.start) && t <= Number(ov.end))
    .map((ov) => ({ ov, alpha: 1.0 }));
}

function drawTimedOverlay(targetCtx, ov, alpha = 1.0, recordHits = false) {
  if (!ov) return;
  const W = 1080, H = 1920;
  targetCtx.save();
  targetCtx.globalAlpha = Math.max(0, Math.min(1, alpha));

  if (ov.kind === "scripture") {
    const oStyle = ov.style || "full";
    const bgColor = ov.bgColor || (oStyle === "fullWarm" ? "#f5efe2" : "#0f172a");
    const bgOpacity = ov.bgOpacity !== undefined ? Number(ov.bgOpacity) : (oStyle === "banner" ? 86 : 94);
    const textColor = ov.textColor || (oStyle === "fullWarm" ? "#1e293b" : "#f8fafc");
    const accentColor = ov.accentColor || (oStyle === "fullWarm" ? "#8b5e3c" : "#f3c84b");
    const fontFamily = ov.font || "Noto Serif KR";
    const fontSize = Math.max(30, Math.min(96, Number(ov.fontSize) || 54));
    const lineH = fontSize * Math.max(1.1, Math.min(2.0, Number(ov.lineHeight) || 1.45));
    const align = ov.align || "center";
    const cx = Number(ov.x) || 540;
    const cy = Number(ov.y) || 960;
    const cardW = Math.max(480, Math.min(1040, Number(ov.cardWidth) || 900));
    const padX = oStyle === "full" || oStyle === "fullWarm" ? 72 : 54;
    const wrapW = Math.max(260, cardW - padX * 2);

    const refStr = String(ov.refText || "").trim();
    const bodyLines = _wrapRichLines(targetCtx, ov.bodyText || "", wrapW, fontFamily, "600", fontSize, -0.5);
    const refBlockH = refStr ? Math.round(fontSize * 1.15) : 0;
    const bodyH = Math.max(lineH, bodyLines.length * lineH);
    const cardPadY = 64;
    const boxH = refBlockH + bodyH + cardPadY * 2;
    const boxX = cx - cardW / 2;
    const boxY = cy - boxH / 2;

    if (oStyle === "full") {
      targetCtx.fillStyle = hexToRgba(bgColor, bgOpacity);
      targetCtx.fillRect(0, 0, W, H);
      const rg = targetCtx.createRadialGradient(W / 2, cy, 40, W / 2, cy, 760);
      rg.addColorStop(0, "rgba(255,255,255,0.09)");
      rg.addColorStop(1, "rgba(0,0,0,0.18)");
      targetCtx.fillStyle = rg;
      targetCtx.fillRect(0, 0, W, H);
      targetCtx.strokeStyle = hexToRgba(accentColor, 38);
      targetCtx.lineWidth = 3;
      targetCtx.strokeRect(56, 86, W - 112, H - 172);
    } else if (oStyle === "fullWarm") {
      targetCtx.fillStyle = hexToRgba(bgColor, bgOpacity);
      targetCtx.fillRect(0, 0, W, H);
      const pat = targetCtx.createPattern(getStoneTextureCanvas(), "repeat");
      if (pat) {
        targetCtx.save();
        targetCtx.globalAlpha *= 0.85;
        targetCtx.fillStyle = pat;
        targetCtx.fillRect(0, 0, W, H);
        targetCtx.restore();
      }
      targetCtx.strokeStyle = hexToRgba(accentColor, 48);
      targetCtx.lineWidth = 4;
      targetCtx.strokeRect(54, 84, W - 108, H - 168);
      targetCtx.strokeStyle = hexToRgba(accentColor, 26);
      targetCtx.lineWidth = 2;
      targetCtx.strokeRect(72, 102, W - 144, H - 204);
    } else if (oStyle === "videoCover") {
      const { topH, winH } = state.layout === "split" ? getSplitMetrics() : { topH: 360, winH: 1200 };
      targetCtx.fillStyle = hexToRgba(bgColor, bgOpacity);
      targetCtx.fillRect(0, topH, W, winH);
      targetCtx.fillStyle = hexToRgba(accentColor, 80);
      targetCtx.fillRect(0, topH, W, 5);
      targetCtx.fillRect(0, topH + winH - 5, W, 5);
    } else if (oStyle === "card") {
      targetCtx.fillStyle = "rgba(8, 12, 20, 0.68)";
      targetCtx.fillRect(0, 0, W, H);
      targetCtx.save();
      targetCtx.shadowColor = "rgba(0,0,0,0.52)";
      targetCtx.shadowBlur = 42;
      targetCtx.fillStyle = hexToRgba(bgColor, bgOpacity);
      roundRect(targetCtx, boxX, boxY, cardW, boxH, 32);
      targetCtx.fill();
      targetCtx.shadowColor = "transparent";
      targetCtx.strokeStyle = hexToRgba(accentColor, 68);
      targetCtx.lineWidth = 3.5;
      roundRect(targetCtx, boxX, boxY, cardW, boxH, 32);
      targetCtx.stroke();
      targetCtx.restore();
    } else {
      // banner: floating translucent box with no full-screen dim
      targetCtx.save();
      targetCtx.shadowColor = "rgba(0,0,0,0.40)";
      targetCtx.shadowBlur = 24;
      targetCtx.fillStyle = hexToRgba(bgColor, bgOpacity);
      roundRect(targetCtx, boxX, boxY, cardW, boxH, 24);
      targetCtx.fill();
      targetCtx.shadowColor = "transparent";
      targetCtx.strokeStyle = hexToRgba(accentColor, 55);
      targetCtx.lineWidth = 2.5;
      roundRect(targetCtx, boxX, boxY, cardW, boxH, 24);
      targetCtx.stroke();
      targetCtx.restore();
    }

    // Accent bar above reference/body
    const contentTopY = cy - (refBlockH + bodyH) / 2;
    targetCtx.fillStyle = accentColor;
    roundRect(targetCtx, cx - 54, contentTopY - 26, 108, 6, 3);
    targetCtx.fill();

    // Reference header
    let bodyTopY = contentTopY;
    if (refStr) {
      const refSz = Math.round(Math.max(28, fontSize * 0.62));
      targetCtx.save();
      targetCtx.font = `700 ${refSz}px "Pretendard", "${fontFamily}", "Noto Sans KR", sans-serif`;
      targetCtx.fillStyle = accentColor;
      targetCtx.textAlign = align === "left" ? "left" : "center";
      targetCtx.textBaseline = "middle";
      const rx = align === "left" ? boxX + padX : cx;
      targetCtx.fillText(refStr, rx, contentTopY + refBlockH * 0.38);
      targetCtx.restore();
      bodyTopY = contentTopY + refBlockH + 6;
    }

    // Rich-text Scripture body lines
    bodyLines.forEach((ln, idx) => {
      if (!ln) return;
      drawRichLine(targetCtx, ln, {
        align,
        centerX: cx,
        topY: bodyTopY + idx * lineH,
        baseSize: fontSize,
        defaultColor: textColor,
        accentColor,
        hlColor: accentColor,
        fontFamily,
        fontWeight: "600",
        letterSpacing: -0.5,
        strokeOn: false,
        shadowOn: oStyle !== "fullWarm",
        shadowBlur: 12,
        shadowAlpha: 45,
        glowOn: false,
        strikeWidth: 4,
      });
    });

    if (recordHits) {
      const hx = (oStyle === "card" || oStyle === "banner") ? boxX : cx - cardW / 2;
      const hy = (oStyle === "card" || oStyle === "banner") ? boxY : Math.max(40, contentTopY - 40);
      const hh = (oStyle === "card" || oStyle === "banner") ? boxH : refBlockH + bodyH + 80;
      hitBoxes.push({ id: `overlay:${ov.id}`, label: `말씀 카드${refStr ? " · " + refStr : ""}`, x: hx, y: hy, w: cardW, h: hh });
      if (oStyle === "card" || oStyle === "banner") {
        const handleX = hx + cardW;
        const handleY = hy + hh;
        hitBoxes.push({ id: `overlayResize:${ov.id}`, label: "크기 조절", x: handleX - 28, y: handleY - 28, w: 56, h: 56 });
        if (selectedOverlayId === ov.id || hoveredBox?.id === `overlay:${ov.id}` || draggingBox?.id === `overlay:${ov.id}`) {
          targetCtx.save();
          targetCtx.fillStyle = "#0891b2";
          targetCtx.strokeStyle = "#ffffff";
          targetCtx.lineWidth = 3;
          targetCtx.beginPath(); targetCtx.arc(handleX, handleY, 18, 0, Math.PI * 2); targetCtx.fill(); targetCtx.stroke();
          targetCtx.fillStyle = "#ffffff"; targetCtx.font = '800 20px "Pretendard", sans-serif';
          targetCtx.textAlign = "center"; targetCtx.textBaseline = "middle";
          targetCtx.fillText("↘", handleX, handleY + 1);
          targetCtx.restore();
        }
      }
    }
  } else if (ov.kind === "image") {
    const dimPct = Math.max(0, Math.min(100, Number(ov.backdropDim) || 0));
    if (dimPct > 0) {
      targetCtx.fillStyle = hexToRgba(ov.backdropColor || "#0a0f1d", dimPct);
      targetCtx.fillRect(0, 0, W, H);
    }

    const cx = Number(ov.x) || 540;
    const cy = Number(ov.y) || 960;
    const dw = Math.max(120, Math.min(1080, Number(ov.width) || 760));
    const img = ensureMediaImageLoaded(ov.mediaFile);
    const dh = img ? Math.round(dw * (img.naturalHeight / Math.max(1, img.naturalWidth))) : Math.round(dw * 0.62);
    const dx = cx - dw / 2;
    const dy = cy - dh / 2;
    const radius = Math.max(0, Math.min(80, Number(ov.radius) || 0));
    const imgOp = Math.max(0.1, Math.min(1.0, (Number(ov.opacity) ?? 100) / 100));

    if (img) {
      targetCtx.save();
      if (ov.shadowOn) {
        targetCtx.shadowColor = "rgba(0,0,0,0.48)";
        targetCtx.shadowBlur = 32;
        targetCtx.shadowOffsetY = 10;
        targetCtx.fillStyle = "#000000";
        roundRect(targetCtx, dx, dy, dw, dh, radius);
        targetCtx.fill();
        targetCtx.shadowColor = "transparent";
      }
      targetCtx.globalAlpha *= imgOp;
      roundRect(targetCtx, dx, dy, dw, dh, radius);
      targetCtx.clip();
      targetCtx.drawImage(img, dx, dy, dw, dh);
      targetCtx.restore();
      if (ov.borderOn && Number(ov.borderWidth) > 0) {
        targetCtx.save();
        targetCtx.strokeStyle = ov.borderColor || "#f3c84b";
        targetCtx.lineWidth = Number(ov.borderWidth);
        roundRect(targetCtx, dx, dy, dw, dh, radius);
        targetCtx.stroke();
        targetCtx.restore();
      }
    } else if (recordHits) {
      targetCtx.save();
      targetCtx.fillStyle = "rgba(16, 185, 129, 0.14)";
      targetCtx.strokeStyle = "rgba(52, 211, 153, 0.85)";
      targetCtx.setLineDash([10, 6]);
      targetCtx.lineWidth = 4;
      roundRect(targetCtx, dx, dy, dw, dh, Math.max(12, radius));
      targetCtx.fill(); targetCtx.stroke(); targetCtx.setLineDash([]);
      targetCtx.fillStyle = "#a7f3d0";
      targetCtx.font = '700 30px "Pretendard", sans-serif';
      targetCtx.textAlign = "center"; targetCtx.textBaseline = "middle";
      targetCtx.fillText("삽입 이미지를 업로드하거나 선택하세요", cx, cy);
      targetCtx.restore();
    }

    if (recordHits) {
      hitBoxes.push({ id: `overlay:${ov.id}`, label: "삽입 이미지", x: dx, y: dy, w: dw, h: dh });
      const handleX = dx + dw;
      const handleY = dy + dh;
      hitBoxes.push({ id: `overlayResize:${ov.id}`, label: "이미지 크기 조절", x: handleX - 28, y: handleY - 28, w: 56, h: 56 });
      if (selectedOverlayId === ov.id || hoveredBox?.id === `overlay:${ov.id}` || draggingBox?.id === `overlay:${ov.id}`) {
        targetCtx.save();
        targetCtx.fillStyle = "#059669";
        targetCtx.strokeStyle = "#ffffff";
        targetCtx.lineWidth = 3;
        targetCtx.beginPath(); targetCtx.arc(handleX, handleY, 18, 0, Math.PI * 2); targetCtx.fill(); targetCtx.stroke();
        targetCtx.fillStyle = "#ffffff"; targetCtx.font = '800 20px "Pretendard", sans-serif';
        targetCtx.textAlign = "center"; targetCtx.textBaseline = "middle";
        targetCtx.fillText("↘", handleX, handleY + 1);
        targetCtx.restore();
      }
    }
  }
  targetCtx.restore();
}

function exportTimedOverlayPngDataUrl(ov) {
  const off = document.createElement("canvas");
  off.width = 1080; off.height = 1920;
  drawTimedOverlay(off.getContext("2d"), ov, 1.0, false);
  return off.toDataURL("image/png");
}

function renderCanvas() {
  const W = 1080, H = 1920;
  if (showingOutroPreview) {
    drawOutroCanvas(ctx, true);
    return;
  }

  drawStaticOverlay(ctx, true);

  const activeOverlays = _getActiveOverlaysForCanvas();
  const belowOverlays = activeOverlays.filter((x) => x.ov.layer === "below_sub");
  const aboveOverlays = activeOverlays.filter((x) => x.ov.layer !== "below_sub");
  const hideSubNow = activeOverlays.some((x) => !!x.ov.hideCaptions);

  // Timed overlays placed BELOW speech subtitles
  belowOverlays.forEach((x) => drawTimedOverlay(ctx, x.ov, x.alpha, true));

  // Full-width subtitle band preview (mode == "band")
  if (state.capOn && !hideSubNow && state.subBgMode === "band") {
    const bh = Number(state.subBandH) || 210;
    const cy = Number(state.capY) || 1455;
    ctx.save();
    ctx.fillStyle = hexToRgba(state.capBoxColor, Number(state.capBoxAlpha) || 78);
    ctx.fillRect(0, cy - bh / 2, W, bh);
    ctx.restore();
  }

  // Timed Speech Subtitle Preview (1:1 with FFmpeg ASS position)
  if (state.capOn && !hideSubNow) {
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

  // Timed overlays placed ABOVE speech subtitles (full-screen scripture cards, images)
  aboveOverlays.forEach((x) => drawTimedOverlay(ctx, x.ov, x.alpha, true));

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
  if (hit.id.startsWith("overlay:")) {
    const ovId = hit.id.slice(8);
    const ov = timedOverlays.find((o) => o.id === ovId);
    if (!ov) return;
    selectedOverlayId = ovId;
    dragStartVal = { x: Number(ov.x) || 540, y: Number(ov.y) || 960, ovId };
    document.getElementById("nudgeTargetLabel").textContent = ov.kind === "image" ? "삽입 이미지" : "말씀 카드";
    renderOverlayList();
    renderOverlayEditor();
  } else if (hit.id.startsWith("overlayResize:")) {
    const ovId = hit.id.slice(14);
    const ov = timedOverlays.find((o) => o.id === ovId);
    if (!ov) return;
    selectedOverlayId = ovId;
    dragStartVal = {
      width: Number(ov.kind === "image" ? ov.width : ov.cardWidth) || 760,
      cx: Number(ov.x) || 540,
      ovId,
    };
    document.getElementById("nudgeTargetLabel").textContent = "크기 조절";
  } else {
    document.getElementById("nudgeTargetLabel").textContent = TARGET_LABELS[hit.id] || hit.id;
    if (hit.id === "logo") dragStartVal = { x: Number(state.logoX), y: Number(state.logoY) };
    else if (hit.id === "badge") dragStartVal = { x: Math.round(hit.x + 6), y: Number(state.badgeY), w: hit.w - 12 };
    else if (hit.id === "title") dragStartVal = { x: 0, y: Number(state.titleY), h: hit.h };
    else if (hit.id === "caption") dragStartVal = { x: 0, y: Number(state.capY) };
    else if (hit.id === "footer") dragStartVal = { x: 0, y: Number(state.footerY) };
    else if (hit.id === "outroLogo") dragStartVal = { x: Number(state.outroLogoX), y: Number(state.outroLogoY) };
    else if (hit.id === "outroText") dragStartVal = { x: Number(state.outroTextX), y: Number(state.outroTextY) };
  }
  dragStartMouse = pt;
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

    if (draggingBox.id.startsWith("overlayResize:")) {
      const ov = timedOverlays.find((o) => o.id === dragStartVal.ovId);
      if (ov) {
        const nextW = Math.round(dragStartVal.width + dx * 2);
        if (ov.kind === "image") {
          ov.width = Math.max(120, Math.min(1080, nextW));
        } else {
          ov.cardWidth = Math.max(480, Math.min(1040, nextW));
        }
        renderOverlayEditor();
      }
      renderCanvas();
      draggingBox = hitBoxes.find((b) => b.id === draggingBox.id) || draggingBox;
      return;
    } else if (draggingBox.id.startsWith("overlay:")) {
      const ov = timedOverlays.find((o) => o.id === dragStartVal.ovId);
      if (ov) {
        const minX = ov.kind === "image" ? 0 : 60;
        const maxX = ov.kind === "image" ? 1080 : 1020;
        const minY = ov.kind === "image" ? 0 : 120;
        const maxY = ov.kind === "image" ? 1920 : 1800;
        let nx = Math.round(Math.max(minX, Math.min(maxX, dragStartVal.x + dx)));
        let ny = Math.round(Math.max(minY, Math.min(maxY, dragStartVal.y + dy)));
        if (state.snapGuideOn && Math.abs(nx - 540) < 18) { nx = 540; snapGuides.vx = true; }
        if (state.snapGuideOn) {
          const sy = _snapYCenter(ny, true);
          if (sy.snapped) { ny = Math.round(sy.y); snapGuides.hy = true; snapGuides.targetY = sy.y; snapGuides.yLabel = sy.label; }
        }
        ov.x = nx;
        ov.y = ny;
        renderOverlayEditor();
      }
      renderCanvas();
      draggingBox = hitBoxes.find((b) => b.id === draggingBox.id) || draggingBox;
      return;
    } else if (draggingBox.id === "logo") {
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
  renderTimelineMarkers();
  renderFullRangeSlider();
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

  // Top-level Studio Mode Switcher (sermon | worship | event)
  document.querySelectorAll(".studio-mode-btn").forEach((btn) => {
    btn.onclick = () => switchStudioMode(btn.dataset.studioMode, true);
  });
  document.getElementById("skipAiAnalyze")?.addEventListener("change", () => saveDraftState());

  // 6 Sidebar Tabs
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

  // Nudge Pad (supports main elements + outro elements + timed overlays!)
  document.querySelectorAll(".nudge-btn").forEach((btn) => {
    btn.onclick = () => {
      const [dx, dy] = btn.dataset.nudge.split(",").map(Number);
      if (selectedTargetId && selectedTargetId.startsWith("overlay:")) {
        const ovId = selectedTargetId.slice(8);
        const ov = timedOverlays.find((o) => o.id === ovId);
        if (ov) {
          const minX = ov.kind === "image" ? 0 : 60;
          const maxX = ov.kind === "image" ? 1080 : 1020;
          const minY = ov.kind === "image" ? 0 : 120;
          const maxY = ov.kind === "image" ? 1920 : 1800;
          ov.x = Math.max(minX, Math.min(maxX, (Number(ov.x) || 540) + dx * nudgeStep));
          ov.y = Math.max(minY, Math.min(maxY, (Number(ov.y) || 960) + dy * nudgeStep));
          renderOverlayEditor();
        }
      } else if (selectedTargetId === "title") state.titleY = Math.max(30, Math.min(1650, state.titleY + dy * nudgeStep));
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
    const inField = ["INPUT", "TEXTAREA", "SELECT", "BUTTON"].includes(e.target.tagName);
    if (!inField && !e.ctrlKey && !e.metaKey && !e.altKey) {
      if (e.code === "Space" && currentJob && videoEl.src) { e.preventDefault(); togglePreviewPlay(); return; }
      if (e.code === "KeyI" && currentJob && videoEl.src) { e.preventDefault(); setClipStartFromPlayhead(); return; }
      if (e.code === "KeyO" && currentJob && videoEl.src) { e.preventDefault(); setClipEndFromPlayhead(); return; }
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
  videoEl.addEventListener("loadedmetadata", () => {
    if (isFinite(videoEl.duration) && videoEl.duration > 0) {
      fullVideoDuration = Math.max(fullVideoDuration, videoEl.duration);
      renderFullRangeSlider();
    }
  });

  videoEl.addEventListener("timeupdate", () => {
    const s = Number(state.clipStart) || 0;
    const e = Number(state.clipEnd) || 60;
    const cur = videoEl.currentTime;
    if (isPlayingPreview && !isScoutingOutsideClip && e > s && cur >= e) {
      pausePreviewPlay();
      videoEl.currentTime = s;
      return;
    }
    const scrub = document.getElementById("clipScrubber");
    scrub.min = s; scrub.max = Math.max(s + 1, e);
    scrub.value = Math.max(s, Math.min(Math.max(s + 1, e), cur));
    document.getElementById("timeReadout").textContent = `${fmtTime(cur)} / ${fmtTime(isScoutingOutsideClip ? fullVideoDuration : e)}`;
    updateRangePlayhead(cur);
    highlightCurrentSubRow(cur);
    if (state.layout === "blur" && Math.abs(videoBgEl.currentTime - cur) > 0.25) {
      videoBgEl.currentTime = cur;
    }
    renderCanvas();
  });

  document.getElementById("clipScrubber").addEventListener("input", (e) => {
    isScoutingOutsideClip = false;
    const t = Number(e.target.value);
    if (videoEl.src) {
      videoEl.currentTime = t;
      if (state.layout === "blur") videoBgEl.currentTime = t;
    }
    updateRangePlayhead(t);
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
  state = { ..._buildModeDefaultState(studioMode), ...keepContent };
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
  if (!isScoutingOutsideClip && (videoEl.currentTime < s || videoEl.currentTime >= e - 0.15)) {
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
    const warnBanner = document.getElementById("installWarnBanner");
    const warnText = document.getElementById("installWarnText");
    if (warnBanner && warnText) {
      if (sys.install_warning && sys.install_warning.warning && sys.install_warning.message) {
        warnText.textContent = "⚠️ " + sys.install_warning.message;
        warnBanner.style.display = "flex";
      } else {
        warnBanner.style.display = "none";
      }
    }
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
    else if (!prev && bgmTracks.length > 0 && STUDIO_MODES[studioMode]?.defaultBgmOnFirstLoad && !localStorage.getItem(STUDIO_MODES[studioMode].storageKey)) {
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
      el.innerHTML = '<div class="val-hint">아직 불러온 작업이 없습니다.</div>';
      return;
    }
    el.innerHTML = "";
    const modeLabelMap = { sermon: "설교", worship: "찬양", event: "행사" };
    res.jobs.forEach((j) => {
      const mKey = modeLabelMap[j.studio_mode] ? j.studio_mode : "sermon";
      const row = document.createElement("div");
      row.className = "job-item";
      const reTitle = j.skip_ai ? "이 영상에 AI 음성분석 및 5구간 추천 실행" : "기존 녹취록으로 새 5구간 재추천";
      const reLabel = j.skip_ai ? "AI분석" : "AI재추천";
      row.innerHTML = `
        <div class="job-item-info">
          <div class="job-item-title">
            <span class="job-mode-tag ${mKey}">${modeLabelMap[mKey]}</span>${j.skip_ai ? '<span class="job-mode-tag direct">직접편집</span>' : ""}${escapeHtml(j.video_title)}
          </div>
          <div class="job-item-meta">${escapeHtml(j.church_name)} ${escapeHtml(j.pastor_name)} · ${escapeHtml(j.clip_count)}구간 · ${escapeHtml(j.size_mb)}MB</div>
        </div>
        <div style="display:flex; gap:4px; flex-shrink:0;">
          <button class="btn btn-xs" type="button">열기</button>
          <button class="btn btn-xs" type="button" title="${reTitle}">${reLabel}</button>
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
  const skipAi = !!document.getElementById("skipAiAnalyze")?.checked;
  btn.disabled = true; box.style.display = "block";
  document.getElementById("anStage").textContent = "요청 중...";
  document.getElementById("anPct").textContent = "1%";
  document.getElementById("anFill").style.width = "2%";
  document.getElementById("anMsg").textContent = skipAi ? "빠른 편집 준비 중..." : "작업을 시작합니다.";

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
      fd.append("studio_mode", studioMode);
      fd.append("skip_ai", skipAi ? "true" : "false");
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
          studio_mode: studioMode,
          skip_ai: skipAi,
          task_id: taskId,
        }),
      });
    }
    if (!res.ok) throw new Error((await res.json().catch(() => ({}))).detail || "작업 요청 실패");
    pollProgress(
      taskId,
      { stage: "anStage", pct: "anPct", fill: "anFill", msg: "anMsg", eta: "anEta" },
      (data) => { btn.disabled = false; loadJobIntoEditor(data); loadRecentJobs(); showToast(skipAi ? "영상 불러오기 완료!" : "분석 완료!"); },
      (err) => { btn.disabled = false; document.getElementById("anMsg").textContent = "오류: " + err; showToast("작업 실패: " + err, true); },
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
  showToast("작업을 불러왔습니다.");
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
      studio_mode: studioMode,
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

function applyPresetById(presetId, reason = "", deferCommit = false) {
  if (!presetId) return false;
  const m = STUDIO_MODES[studioMode] || STUDIO_MODES.sermon;
  const preset =
    (m.presets && m.presets[presetId]) ||
    STYLE_PRESETS[presetId] ||
    WORSHIP_PRESETS[presetId] ||
    EVENT_PRESETS[presetId];
  if (!preset) return false;
  const meta =
    (m.presetMeta || []).find((p) => p.id === presetId) ||
    Object.values(STUDIO_MODES).flatMap((x) => x.presetMeta || []).find((p) => p.id === presetId);
  const label = meta ? meta.label : presetId;
  Object.keys(preset).forEach((k) => { if (!CONTENT_KEYS.includes(k)) state[k] = preset[k]; });
  state.activePreset = presetId;
  showingOutroPreview = false;
  applyVideoStyle();
  updateBgmAudioSource();
  if (!deferCommit) {
    syncInputsFromState();
    loadFontsAndRender();
    saveDraftState();
    commitHistory();
    showToast(`🎨 "${label}" 프리셋 적용${reason ? " · " + reason : ""}`);
  }
  return true;
}

function renderActChapterStrip() {
  const strip = document.getElementById("actChapterStrip");
  if (!strip) return;
  if (!timelineActs || !timelineActs.length) {
    strip.style.display = "none";
    strip.innerHTML = "";
    return;
  }
  strip.style.display = "flex";
  strip.innerHTML = "";
  timelineActs.forEach((act) => {
    const chip = document.createElement("button");
    chip.type = "button";
    chip.className = "act-chip";
    const lbl = normalizeMultilineText(act.label || act.phase || `구간 #${act.id}`, true);
    chip.innerHTML = `${escapeHtml(lbl)}<span class="act-t">${fmtTime(act.start)}</span>`;
    chip.title = `${lbl} (${fmtTime(act.start)} ~ ${fmtTime(act.end)}) — 클릭하면 해당 시점으로 이동`;
    chip.onclick = () => {
      const targetT = Number(act.start) || 0;
      isScoutingOutsideClip = true;
      if (videoEl.src) seekToSec(targetT);
      if (timelineZoom > 1) {
        const viewDur = fullVideoDuration / timelineZoom;
        timelineViewStart = Math.max(0, Math.min(fullVideoDuration - viewDur, targetT - viewDur * 0.2));
      }
      renderFullRangeSlider();
      updateRangePlayhead(targetT);
      showToast(`${lbl} (${fmtTime(targetT)}) 시점으로 이동 · [I]/[O]로 구간 지정`);
    };
    strip.appendChild(chip);
  });
}

function getTimelineViewBounds() {
  const total = Math.max(1, Number(fullVideoDuration) || 60);
  const z = Math.max(1, Math.min(24, Number(timelineZoom) || 1));
  const viewDur = total / z;
  const maxStart = Math.max(0, total - viewDur);
  const viewStart = Math.max(0, Math.min(maxStart, Number(timelineViewStart) || 0));
  return { total, viewStart, viewDur, viewEnd: viewStart + viewDur };
}

function updateRangePlayhead(curSec) {
  const ph = document.getElementById("rangePlayhead");
  if (!ph) return;
  const { viewStart, viewDur } = getTimelineViewBounds();
  const frac = (Number(curSec || 0) - viewStart) / Math.max(0.1, viewDur);
  if (frac < 0 || frac > 1) {
    ph.style.opacity = "0";
  } else {
    ph.style.opacity = "1";
    ph.style.left = `${(frac * 100).toFixed(3)}%`;
  }
}

function renderFullRangeSlider() {
  const track = document.getElementById("fullRangeTrack");
  const canvasEl = document.getElementById("energyWaveCanvas");
  const box = document.getElementById("rangeSelectionBox");
  const pins = document.getElementById("timelineActPins");
  if (!track || !canvasEl || !box) return;

  const s = Math.max(0, Number(state.clipStart) || 0);
  const e = Math.max(s + 0.5, Number(state.clipEnd) || s + 1);
  if (e > fullVideoDuration) fullVideoDuration = e;
  const { total, viewStart, viewDur, viewEnd } = getTimelineViewBounds();

  const durEl = document.getElementById("fullDurReadout");
  if (durEl) durEl.textContent = `총 ${fmtTime(total)}`;
  const sumEl = document.getElementById("rangeSummaryReadout");
  if (sumEl) sumEl.textContent = `${fmtTime(s)} ~ ${fmtTime(e)} (${Math.round(e - s)}초)`;

  // Draw waveform bars cropped cleanly to current zoom window
  const dpr = Math.min(2, window.devicePixelRatio || 1);
  const cssW = Math.max(200, track.clientWidth || 480);
  const cssH = Math.max(36, track.clientHeight || 44);
  if (canvasEl.width !== Math.round(cssW * dpr) || canvasEl.height !== Math.round(cssH * dpr)) {
    canvasEl.width = Math.round(cssW * dpr);
    canvasEl.height = Math.round(cssH * dpr);
  }
  const wc = canvasEl.getContext("2d");
  wc.save();
  wc.setTransform(dpr, 0, 0, dpr, 0, 0);
  wc.clearRect(0, 0, cssW, cssH);

  // Subtle time grid ticks
  wc.strokeStyle = "rgba(148, 163, 184, 0.14)";
  wc.lineWidth = 1;
  for (let i = 1; i < 4; i++) {
    const gx = (cssW * i) / 4;
    wc.beginPath(); wc.moveTo(gx, 0); wc.lineTo(gx, cssH); wc.stroke();
  }

  if (timelineWaveform && timelineWaveform.length > 0) {
    const wn = timelineWaveform.length;
    const barCount = Math.min(180, Math.max(24, Math.floor(cssW / 3)));
    const barW = cssW / barCount;
    for (let b = 0; b < barCount; b++) {
      const t = viewStart + ((b + 0.5) / barCount) * viewDur;
      const wi = Math.max(0, Math.min(wn - 1, Math.floor((t / total) * wn)));
      const val = Math.max(4, Math.min(100, Number(timelineWaveform[wi]) || 0));
      const bh = Math.max(3, (val / 100) * (cssH - 8));
      const y = cssH - bh - 2;
      if (val >= 72) wc.fillStyle = "#f59e0b";
      else if (val >= 48) wc.fillStyle = "#38bdf8";
      else wc.fillStyle = "#334155";
      wc.fillRect(b * barW + 0.5, y, Math.max(1.2, barW - 1.2), bh);
    }
  } else {
    wc.fillStyle = "rgba(51, 65, 85, 0.65)";
    wc.fillRect(0, cssH / 2 - 1, cssW, 2);
  }
  wc.restore();

  // Position dual-handle selection window
  const leftFrac = (s - viewStart) / viewDur;
  const rightFrac = (e - viewStart) / viewDur;
  if (rightFrac < 0 || leftFrac > 1) {
    box.style.display = "none";
  } else {
    box.style.display = "block";
    const clL = Math.max(0, leftFrac);
    const clR = Math.min(1, rightFrac);
    box.style.left = `${(clL * 100).toFixed(3)}%`;
    box.style.width = `${Math.max(2.5, (clR - clL) * 100).toFixed(3)}%`;
  }

  // Render clickable clip pins (#1..#6)
  if (pins) {
    pins.innerHTML = "";
    ((currentJob && currentJob.clips) || []).forEach((c, idx) => {
      const mid = (Number(c.start) + Number(c.end)) * 0.5;
      if (mid < viewStart || mid > viewEnd) return;
      const pin = document.createElement("button");
      pin.type = "button";
      pin.className = "act-pin" + (idx === activeClipIdx ? " active" : "");
      pin.style.left = `${(((mid - viewStart) / viewDur) * 100).toFixed(2)}%`;
      pin.textContent = String(idx + 1);
      pin.title = `#${idx + 1} ${normalizeMultilineText(c.act_name || c.title || "", true)} (${fmtTime(c.start)}~${fmtTime(c.end)})`;
      pin.onpointerdown = (ev) => ev.stopPropagation();
      pin.onclick = (ev) => { ev.stopPropagation(); selectClip(idx); };
      pins.appendChild(pin);
    });
  }

  updateRangePlayhead(videoEl.src ? videoEl.currentTime : s);
}

function setTimelineZoom(action, anchorFrac = 0.5) {
  const total = Math.max(1, Number(fullVideoDuration) || 60);
  const { viewStart, viewDur } = getTimelineViewBounds();
  const anchorT = viewStart + Math.max(0, Math.min(1, anchorFrac)) * viewDur;

  if (action === "full") {
    timelineZoom = 1;
    timelineViewStart = 0;
  } else if (action === "clip") {
    const s = Number(state.clipStart) || 0;
    const e = Math.max(s + 1, Number(state.clipEnd) || s + 10);
    const targetDur = Math.max(12, (e - s) * 2.5);
    timelineZoom = Math.max(1, Math.min(24, total / targetDur));
    const newDur = total / timelineZoom;
    timelineViewStart = Math.max(0, Math.min(total - newDur, (s + e) * 0.5 - newDur * 0.5));
  } else if (action === "in") {
    timelineZoom = Math.min(24, timelineZoom * 1.8);
    const newDur = total / timelineZoom;
    timelineViewStart = Math.max(0, Math.min(total - newDur, anchorT - anchorFrac * newDur));
  } else if (action === "out") {
    timelineZoom = Math.max(1, timelineZoom / 1.8);
    const newDur = total / timelineZoom;
    timelineViewStart = Math.max(0, Math.min(total - newDur, anchorT - anchorFrac * newDur));
  }
  renderFullRangeSlider();
}

function setClipStartFromPlayhead() {
  if (!videoEl.src) return showToast("먼저 1번 탭에서 영상을 불러와 주세요.", true);
  const t = Number(Math.max(0, videoEl.currentTime || 0).toFixed(1));
  state.clipStart = t;
  if (Number(state.clipEnd) <= t + 1) {
    state.clipEnd = Number(Math.min(fullVideoDuration, t + 10).toFixed(1));
  }
  isScoutingOutsideClip = false;
  syncInputsFromState();
  renderCanvas();
  saveDraftState();
  commitHistory();
  showToast(`시작 시점 지정: ${fmtTime(state.clipStart)}`);
}

function setClipEndFromPlayhead() {
  if (!videoEl.src) return showToast("먼저 1번 탭에서 영상을 불러와 주세요.", true);
  const t = Number(Math.max(1, videoEl.currentTime || 0).toFixed(1));
  state.clipEnd = t;
  if (Number(state.clipStart) >= t - 1) {
    state.clipStart = Number(Math.max(0, t - 10).toFixed(1));
  }
  isScoutingOutsideClip = false;
  syncInputsFromState();
  renderCanvas();
  saveDraftState();
  commitHistory();
  showToast(`종료 시점 지정: ${fmtTime(state.clipEnd)}`);
}

let _rangeDragBound = false;
function bindFullRangeSlider() {
  if (_rangeDragBound) return;
  const track = document.getElementById("fullRangeTrack");
  const handleS = document.getElementById("rangeHandleStart");
  const handleE = document.getElementById("rangeHandleEnd");
  const box = document.getElementById("rangeSelectionBox");
  if (!track || !handleS || !handleE || !box) return;
  _rangeDragBound = true;

  let dragMode = null; // "start" | "end" | "move" | "scout"
  let startClientX = 0;
  let origStart = 0;
  let origEnd = 60;
  let changed = false;

  const clientXToSec = (cx) => {
    const rect = track.getBoundingClientRect();
    const frac = Math.max(0, Math.min(1, (cx - rect.left) / Math.max(1, rect.width)));
    const { viewStart, viewDur } = getTimelineViewBounds();
    return viewStart + frac * viewDur;
  };

  track.addEventListener("pointerdown", (ev) => {
    if (ev.button !== 0) return;
    if (ev.target === handleS) {
      dragMode = "start";
      handleS.classList.add("dragging");
    } else if (ev.target === handleE) {
      dragMode = "end";
      handleE.classList.add("dragging");
    } else if (ev.target === box) {
      dragMode = "move";
    } else {
      dragMode = "scout";
    }
    startClientX = ev.clientX;
    origStart = Number(state.clipStart) || 0;
    origEnd = Math.max(origStart + 1, Number(state.clipEnd) || origStart + 10);
    changed = false;
    track.setPointerCapture(ev.pointerId);

    if (dragMode === "scout") {
      const t = Number(Math.max(0, Math.min(fullVideoDuration, clientXToSec(ev.clientX))).toFixed(1));
      isScoutingOutsideClip = t < origStart || t > origEnd;
      if (videoEl.src) seekToSec(t);
      updateRangePlayhead(t);
      const ro = document.getElementById("timeReadout");
      if (ro) ro.textContent = `${fmtTime(t)} / ${fmtTime(isScoutingOutsideClip ? fullVideoDuration : origEnd)}`;
    }
  });

  track.addEventListener("pointermove", (ev) => {
    if (!dragMode) return;
    const rect = track.getBoundingClientRect();
    const { viewDur } = getTimelineViewBounds();
    const dt = ((ev.clientX - startClientX) / Math.max(1, rect.width)) * viewDur;

    if (dragMode === "start") {
      const ns = Math.max(0, Math.min(origEnd - 1, origStart + dt));
      state.clipStart = Number(ns.toFixed(1));
      isScoutingOutsideClip = false;
      changed = true;
      syncInputsFromState();
      if (videoEl.src) seekToSec(state.clipStart);
    } else if (dragMode === "end") {
      const ne = Math.max(origStart + 1, Math.min(fullVideoDuration, origEnd + dt));
      state.clipEnd = Number(ne.toFixed(1));
      isScoutingOutsideClip = false;
      changed = true;
      syncInputsFromState();
      if (videoEl.src) seekToSec(state.clipEnd);
    } else if (dragMode === "move") {
      const dur = origEnd - origStart;
      const ns = Math.max(0, Math.min(Math.max(0, fullVideoDuration - dur), origStart + dt));
      state.clipStart = Number(ns.toFixed(1));
      state.clipEnd = Number((ns + dur).toFixed(1));
      isScoutingOutsideClip = false;
      changed = true;
      syncInputsFromState();
      if (videoEl.src) seekToSec(state.clipStart);
    } else if (dragMode === "scout") {
      const t = Number(Math.max(0, Math.min(fullVideoDuration, clientXToSec(ev.clientX))).toFixed(1));
      isScoutingOutsideClip = t < origStart || t > origEnd;
      if (videoEl.src) seekToSec(t);
      updateRangePlayhead(t);
    }
  });

  const endDrag = () => {
    if (!dragMode) return;
    handleS.classList.remove("dragging");
    handleE.classList.remove("dragging");
    const wasRange = changed;
    dragMode = null;
    if (wasRange) {
      saveDraftState();
      commitHistory();
    }
  };
  track.addEventListener("pointerup", endDrag);
  track.addEventListener("pointercancel", endDrag);

  track.addEventListener("wheel", (ev) => {
    ev.preventDefault();
    const rect = track.getBoundingClientRect();
    const frac = Math.max(0, Math.min(1, (ev.clientX - rect.left) / Math.max(1, rect.width)));
    setTimelineZoom(ev.deltaY < 0 ? "in" : "out", frac);
  }, { passive: false });
}

function loadJobIntoEditor(job) {
  pausePreviewPlay();
  currentJob = job;
  thumbTimeSec = null;
  timelineZoom = 1;
  timelineViewStart = 0;
  isScoutingOutsideClip = false;
  activeClipIdx = -1;

  const cleanJobTitle = normalizeMultilineText(job.video_title || "설교 영상", true);
  document.getElementById("thumbTimeInfo").textContent = "기본 (1.5초)";
  document.getElementById("currentJobTitle").textContent = cleanJobTitle;

  // Estimate full duration immediately before metadata arrives
  const maxClipEnd = (job.clips || []).reduce((mx, c) => Math.max(mx, Number(c.end) || 0), 60);
  fullVideoDuration = Math.max(1, Number(job.duration_sec) || Number(job.timeline_profile?.duration_sec) || maxClipEnd);
  timelineWaveform = Array.isArray(job.timeline_profile?.waveform) ? job.timeline_profile.waveform : [];
  timelineActs = Array.isArray(job.acts) && job.acts.length
    ? job.acts
    : (Array.isArray(job.timeline_profile?.acts) ? job.timeline_profile.acts : []);

  const srcUrl = `/api/jobs/${encodeURIComponent(job.job_id)}/source`;
  videoEl.src = srcUrl;
  videoBgEl.src = srcUrl;

  document.getElementById("metaDate").value = normalizeMultilineText(job.sermon_date || "", true);
  document.getElementById("metaScripture").value = normalizeMultilineText(job.scripture || "", true);
  document.getElementById("metaSermonTitle").value = normalizeMultilineText(job.sermon_title || cleanJobTitle, true);
  document.getElementById("metaChurchPastor").value = [job.church_name, job.pastor_name].filter(Boolean).join(" · ");
  composeFooter();

  renderActChapterStrip();
  renderFullRangeSlider();

  // Lazily fetch audio waveform & acts for older jobs missing timeline_profile
  if (!timelineWaveform.length && job.job_id) {
    const reqJobId = job.job_id;
    fetch(`/api/jobs/${encodeURIComponent(reqJobId)}/timeline`)
      .then((r) => r.ok ? r.json() : null)
      .then((tp) => {
        if (!tp || currentJob?.job_id !== reqJobId) return;
        if (tp.duration_sec) fullVideoDuration = Math.max(fullVideoDuration, Number(tp.duration_sec));
        if (Array.isArray(tp.waveform)) timelineWaveform = tp.waveform;
        if (Array.isArray(tp.acts) && tp.acts.length) timelineActs = tp.acts;
        renderActChapterStrip();
        renderFullRangeSlider();
      })
      .catch(() => {});
  }

  const list = document.getElementById("clipList");
  list.innerHTML = "";
  (job.clips || []).forEach((c, idx) => {
    c.title = normalizeMultilineText(c.title || "", false);
    c.badge = normalizeMultilineText(c.badge || "", true);
    c.reason = normalizeMultilineText(c.reason || "", true);
    c.act_name = normalizeMultilineText(c.act_name || "", true);

    const card = document.createElement("div");
    card.className = "clip-card";
    card.id = `clip-card-${idx}`;
    const actTag = c.act_name ? ` · ${escapeHtml(c.act_name)}` : "";
    const presetHtml = c.recommended_preset
      ? `<div class="clip-preset-row">
           <span class="clip-preset-pill" title="${escapeHtml(c.preset_reason || "")}">🎨 추천: ${escapeHtml(c.preset_label || c.recommended_preset)}</span>
           <button type="button" class="clip-preset-apply-btn">프리셋 적용</button>
         </div>`
      : "";
    card.innerHTML = `
      <div class="c-top">
        <span>추천 #${idx + 1}${actTag} · ${fmtTime(c.start)} ~ ${fmtTime(c.end)}</span>
        <strong>${Math.round(c.end - c.start)}초</strong>
      </div>
      <div class="c-ttl">${escapeHtml(c.title.replace(/\{[^}]+\}/g, "").replace(/\n/g, " "))}</div>
      <div class="c-rsn">${escapeHtml(c.badge)}${c.reason ? " · " + escapeHtml(c.reason) : ""}</div>
      ${presetHtml}`;
    const applyBtn = card.querySelector(".clip-preset-apply-btn");
    if (applyBtn) {
      applyBtn.onclick = (ev) => {
        ev.stopPropagation();
        applyPresetById(c.recommended_preset, c.preset_reason || "", false);
      };
    }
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
  if (studioMode === "worship") {
    const line1 = [scr, ttl].filter(Boolean).join(" · ");
    const line2 = [date, cp].filter(Boolean).join(" · ");
    state.footerText = [line1, line2].filter(Boolean).join("\n");
  } else if (studioMode === "event") {
    const line1 = [date, ttl, scr ? `(${scr})` : ""].filter(Boolean).join(" ");
    state.footerText = [line1, cp].filter(Boolean).join("\n");
  } else {
    const line1 = [date, ttl, scr ? `(${scr})` : ""].filter(Boolean).join(" ");
    state.footerText = [line1, cp].filter(Boolean).join("\n");
  }
  syncInputsFromState();
  renderCanvas();
  saveDraftState();
}

function selectClip(idx) {
  pausePreviewPlay();
  activeClipIdx = idx;
  isScoutingOutsideClip = false;
  document.querySelectorAll(".clip-card").forEach((el) => el.classList.remove("active"));
  document.getElementById(`clip-card-${idx}`)?.classList.add("active");
  const c = currentJob.clips[idx];
  state.clipStart = Number(c.start);
  state.clipEnd = Number(c.end);
  if (state.layout === "split" && currentJob.scripture && studioMode === "sermon") {
    state.badgeText = normalizeMultilineText(currentJob.scripture, true);
  } else {
    state.badgeText = normalizeMultilineText(c.badge || "", true);
  }
  state.mainTitle = normalizeMultilineText(c.title || "", false);

  // Auto-apply recommended preset when enabled
  const autoPresetChk = document.getElementById("autoApplyRecPreset");
  let appliedLabel = "";
  if (autoPresetChk && autoPresetChk.checked && c.recommended_preset) {
    if (applyPresetById(c.recommended_preset, c.preset_reason || "", true)) {
      appliedLabel = c.preset_label || c.recommended_preset;
    }
  }

  currentSubs = JSON.parse(JSON.stringify(c.subtitles || []));
  activeSubIdx = 0;
  if (!currentSubs.length && (currentJob.segments || []).length) syncSubtitlesFromRange();
  else renderSubEditor();

  syncInputsFromState();
  if (videoEl.readyState >= 1) seekToSec(state.clipStart);
  else videoEl.addEventListener("loadedmetadata", () => seekToSec(state.clipStart), { once: true });
  loadFontsAndRender();
  renderFullRangeSlider();
  saveDraftState();
  commitHistory();
  if (appliedLabel) {
    showToast(`추천 프리셋 "${appliedLabel}" 자동 적용됨`);
  }
}

function nudgeTime(key, delta) {
  isScoutingOutsideClip = false;
  const maxVal = fullVideoDuration > 0 ? fullVideoDuration : 99999;
  const next = Math.max(0, Math.min(maxVal, Number((Number(state[key] || 0) + delta).toFixed(1))));
  state[key] = next;
  if (key === "clipStart" && Number(state.clipEnd) <= next + 1) {
    state.clipEnd = Number(Math.min(maxVal, next + 1).toFixed(1));
  } else if (key === "clipEnd" && Number(state.clipStart) >= next - 1) {
    state.clipStart = Number(Math.max(0, next - 1).toFixed(1));
  }
  syncInputsFromState();
  if (key === "clipStart") seekToSec(state.clipStart);
  else if (key === "clipEnd") seekToSec(state.clipEnd);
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
  if (!currentJob) return showToast("먼저 1번 탭에서 영상을 불러와 주세요.", true);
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
    const cStart = Number(state.clipStart);
    const cEnd = Number(state.clipEnd);
    const timedOverlaysPayload = timedOverlays
      .filter((ov) => Number(ov.end) > cStart && Number(ov.start) < cEnd && Number(ov.end) > Number(ov.start))
      .slice(0, 20)
      .map((ov) => ({
        id: ov.id || "",
        kind: ov.kind || "scripture",
        start: Number(ov.start),
        end: Number(ov.end),
        png_data: exportTimedOverlayPngDataUrl(ov),
        layer: ov.layer === "below_sub" ? "below_sub" : "above_sub",
        fade_sec: Number(ov.fadeSec ?? 0.25),
        hide_captions: !!ov.hideCaptions,
      }));
    const res = await fetch("/api/render", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        job_id: currentJob.job_id,
        start: cStart,
        end: cEnd,
        overlay_png: overlayPng,
        outro_png: outroPng,
        timed_overlays: timedOverlaysPayload,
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
        if (sb && data?.message) {
          let html = `<strong style="color:#6ee7b7;">${escapeHtml(data.message)}</strong>`;
          if (data.should_shutdown) {
            html += `<div style="margin-top:6px; color:#fde68a; font-size:12px;">잠시 후 현재 서버가 자동 종료됩니다. 새 버전 설치 후 다시 실행해 주세요.</div>`;
          }
          sb.innerHTML = html;
        }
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

async function shutdownServer() {
  const ok = confirm(
    "설교 숏츠 스튜디오 백그라운드 서버를 완전히 종료할까요?\n\n" +
    "(브라우저 창만 닫아도 백그라운드 서버는 계속 켜져 있으므로, 작업을 마쳤거나 업데이트 직전에 이 버튼으로 종료하시면 깔끔합니다.)"
  );
  if (!ok) return;
  try { saveDraftState(); } catch {}
  const btn = document.getElementById("shutdownBtn");
  if (btn) { btn.disabled = true; btn.textContent = "종료 중..."; }
  showToast("서버를 안전하게 종료하는 중...");
  try {
    await fetch("/api/shutdown", { method: "POST" });
  } catch {}
  const overlay = document.getElementById("serverStoppedOverlay");
  if (overlay) overlay.style.display = "flex";
}

// ---------- Multi-Mode Studio Switcher ----------
function renderPresetButtons() {
  const grp = document.getElementById("presetBtnGroup");
  if (!grp) return;
  const m = STUDIO_MODES[studioMode] || STUDIO_MODES.sermon;
  grp.innerHTML = "";
  m.presetMeta.forEach((p) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "p-btn" + (p.cls ? " " + p.cls : "") + (state.activePreset === p.id ? " active" : "");
    btn.dataset.preset = p.id;
    btn.textContent = p.label;
    btn.onclick = () => {
      const preset = m.presets[p.id];
      if (!preset) return;
      Object.keys(preset).forEach((k) => { if (!CONTENT_KEYS.includes(k)) state[k] = preset[k]; });
      showingOutroPreview = false;
      syncInputsFromState();
      applyVideoStyle();
      updateBgmAudioSource();
      loadFontsAndRender();
      saveDraftState();
      commitHistory();
      showToast(`"${p.label}" 스타일 적용 (문구·자막 유지)`);
    };
    grp.appendChild(btn);
  });
}

function applyModeLabels() {
  const m = STUDIO_MODES[studioMode] || STUDIO_MODES.sermon;
  const L = m.uiLabels;
  const setTxt = (id, txt) => { const el = document.getElementById(id); if (el) el.textContent = txt; };
  const setPh = (id, ph) => { const el = document.getElementById(id); if (el) el.placeholder = ph; };

  document.querySelectorAll(".studio-mode-btn").forEach((b) => {
    b.classList.toggle("active", b.dataset.studioMode === studioMode);
  });
  setTxt("srcCardTitle", L.srcCardTitle);
  setTxt("lblChurchName", L.lblChurchName);
  setTxt("lblPastorName", L.lblPastorName);
  setPh("pastorName", L.pastorPlaceholder);
  setTxt("recentJobsTitle", L.recentJobsTitle);
  setTxt("clipListTitle", L.clipListTitle);
  setTxt("subTimelineTitle", L.subTimelineTitle);
  setTxt("badgeCardTitle", L.badgeCardTitle);
  setPh("badgeText", L.badgePlaceholder);
  setTxt("metaCardTitle", L.metaCardTitle);
  setTxt("lblMetaDate", L.lblMetaDate);
  setTxt("lblMetaScripture", L.lblMetaScripture);
  setPh("metaScripture", L.metaScripturePh);
  setTxt("lblMetaSermonTitle", L.lblMetaSermonTitle);
  setPh("metaSermonTitle", L.metaTitlePh);
  setTxt("lblMetaChurchPastor", L.lblMetaChurchPastor);
  setPh("metaChurchPastor", L.metaChurchPh);
  setTxt("capStyleCardTitle", L.capStyleCardTitle);
  setTxt("analyzeBtn", L.analyzeBtnText);
}

function switchStudioMode(mode, saveCurrent = true) {
  if (!STUDIO_MODES[mode]) return;
  if (saveCurrent && mode !== studioMode) {
    saveDraftState();
  }
  studioMode = mode;
  showingOutroPreview = false;
  pausePreviewPlay();

  const ws = loadModeWorkspace(mode);
  state = ws.state;
  currentSubs = ws.currentSubs;
  timedOverlays = ws.timedOverlays;
  selectedOverlayId = timedOverlays[0]?.id || null;
  activeSubIdx = 0;

  const skipChk = document.getElementById("skipAiAnalyze");
  if (skipChk) skipChk.checked = !!ws.skipAi;
  _applyMetaFields(ws.meta);

  applyModeLabels();
  renderPresetButtons();
  syncInputsFromState();
  applyVideoStyle();
  updateBgmAudioSource();
  renderSubEditor();
  renderOverlayList();
  renderOverlayEditor();
  renderTimelineMarkers();
  renderFullRangeSlider();
  loadLogoImageFromState();
  loadFontsAndRender();

  // Reset undo history cleanly for the switched mode workspace
  historyStack = [];
  historyIndex = -1;
  commitHistory();
  saveDraftState();
  showToast(`"${STUDIO_MODES[mode].label} 스튜디오" 모드로 전환했습니다.`);
}

// ---------- Bulk Lyrics / Caption Helper ----------
function toggleBulkLyrics(forceOpen) {
  const wrap = document.getElementById("bulkLyricsWrap");
  if (!wrap) return;
  const open = typeof forceOpen === "boolean" ? forceOpen : !wrap.classList.contains("open");
  wrap.classList.toggle("open", open);
}

function applyBulkLyrics() {
  const ta = document.getElementById("bulkLyricsInput");
  if (!ta) return;
  const lines = ta.value.split("\n").map((s) => s.trim()).filter(Boolean);
  if (!lines.length) return showToast("붙여넣을 가사나 자막 줄을 입력해 주세요.", true);
  const s = Number(state.clipStart) || 0;
  const e = Math.max(s + 2, Number(state.clipEnd) || 60);
  const step = (e - s) / lines.length;
  currentSubs = lines.map((txt, idx) => ({
    start: Number((s + idx * step).toFixed(2)),
    end: Number((s + (idx + 1) * step).toFixed(2)),
    text: txt,
  }));
  activeSubIdx = 0;
  renderSubEditor();
  renderCanvas();
  saveDraftState();
  commitHistory();
  toggleBulkLyrics(false);
  showToast(`${lines.length}줄을 현재 구간(${fmtTime(s)}~${fmtTime(e)})에 균등 배분했습니다.`);
}

function quickJumpToInsert() {
  document.querySelectorAll(".tab-btn").forEach((b) => b.classList.toggle("active", b.dataset.tab === "tab-insert"));
  document.querySelectorAll(".tab-pane").forEach((p) => p.classList.toggle("active", p.id === "tab-insert"));
  addScriptureOverlay();
}

// ---------- Media Insert Image Library ----------
async function loadMediaList() {
  try {
    const res = await fetch("/api/media").then((r) => r.json());
    mediaFiles = res.files || [];
    const strip = document.getElementById("mediaQuickStrip");
    if (!strip) return;
    strip.innerHTML = "";
    const selOv = timedOverlays.find((o) => o.id === selectedOverlayId);
    if (!mediaFiles.length) {
      strip.innerHTML = '<span class="val-hint">업로드된 삽입 이미지가 없습니다.</span>';
      return;
    }
    mediaFiles.forEach((f) => {
      const chip = document.createElement("div");
      chip.className = "asset-chip" + (selOv && selOv.kind === "image" && selOv.mediaFile === f ? " active" : "");
      chip.title = f;
      const img = document.createElement("img");
      img.src = `/api/media/${encodeURIComponent(f)}`;
      chip.onclick = () => {
        if (selOv && selOv.kind === "image") {
          selOv.mediaFile = f;
          ensureMediaImageLoaded(f);
          renderOverlayList();
          renderOverlayEditor();
          loadMediaList();
          renderCanvas();
          saveDraftState();
          commitHistory();
        } else {
          addImageOverlay(f);
        }
      };
      const del = document.createElement("button");
      del.className = "del-x";
      del.textContent = "✕";
      del.title = "이미지 삭제";
      del.onclick = async (e) => {
        e.stopPropagation();
        if (!confirm(`"${f}" 이미지를 삭제할까요?`)) return;
        await fetch(`/api/media/${encodeURIComponent(f)}`, { method: "DELETE" });
        delete mediaImgCache[f];
        timedOverlays.forEach((o) => { if (o.mediaFile === f) o.mediaFile = ""; });
        await loadMediaList();
        renderOverlayList();
        renderCanvas();
        saveDraftState();
      };
      chip.appendChild(img);
      chip.appendChild(del);
      strip.appendChild(chip);
    });
  } catch {}
}

async function uploadMediaFile(input) {
  if (!input.files.length) return;
  const fd = new FormData();
  fd.append("file", input.files[0]);
  const res = await fetch("/api/upload-media", { method: "POST", body: fd });
  if (!res.ok) {
    input.value = "";
    return showToast("이미지 업로드 실패 (PNG/JPG/WEBP)", true);
  }
  const data = await res.json();
  ensureMediaImageLoaded(data.filename);
  const sel = timedOverlays.find((o) => o.id === selectedOverlayId);
  if (sel && sel.kind === "image") {
    sel.mediaFile = data.filename;
    renderOverlayList();
    renderOverlayEditor();
    renderCanvas();
    saveDraftState();
    commitHistory();
  } else {
    addImageOverlay(data.filename);
  }
  await loadMediaList();
  showToast("삽입 이미지가 업로드되었습니다!");
  input.value = "";
}

// ---------- Timed Overlays CRUD, Editor & Timeline Markers ----------
function _getDefaultOverlayRange(defaultLen = 5.0) {
  const cStart = Number(state.clipStart) || 0;
  const cEnd = Math.max(cStart + 2, Number(state.clipEnd) || 60);
  const playhead = videoEl.src ? Number(videoEl.currentTime) : cStart;
  const s = Math.max(cStart, Math.min(cEnd - 1, Number.isFinite(playhead) ? playhead : cStart));
  const e = Math.min(cEnd, Number((s + defaultLen).toFixed(1)));
  return { start: Number(s.toFixed(1)), end: Number(Math.max(s + 1.0, e).toFixed(1)) };
}

function addScriptureOverlay() {
  const { start, end } = _getDefaultOverlayRange(5.0);
  const ov = {
    id: `ov_${Date.now().toString(36)}_${Math.random().toString(36).slice(2, 5)}`,
    kind: "scripture",
    start,
    end,
    layer: "above_sub",
    fadeSec: 0.25,
    hideCaptions: true,
    style: "full",
    refText: "로마서 8장 28절",
    bodyText: "우리가 알거니와\n{c}하나님을 사랑하는 자{/c} 곧 그의 뜻대로\n부르심을 입은 자들에게는",
    font: "Noto Serif KR",
    fontSize: 54,
    lineHeight: 1.45,
    align: "center",
    bgColor: "#101828",
    bgOpacity: 95,
    textColor: "#f8fafc",
    accentColor: "#f3c84b",
    x: 540,
    y: 960,
    cardWidth: 920,
  };
  timedOverlays.push(ov);
  selectedOverlayId = ov.id;
  selectedTargetId = `overlay:${ov.id}`;
  showingOutroPreview = false;
  document.getElementById("nudgeTargetLabel").textContent = "말씀 카드";
  renderOverlayList();
  renderOverlayEditor();
  renderTimelineMarkers();
  renderCanvas();
  saveDraftState();
  commitHistory();
  showToast("말씀 카드가 추가되었습니다. 내용·시간·스타일을 조절하세요!");
}

function addImageOverlay(mediaFile = "") {
  const { start, end } = _getDefaultOverlayRange(4.0);
  const chosenFile = mediaFile || mediaFiles[0] || "";
  if (chosenFile) ensureMediaImageLoaded(chosenFile);
  const ov = {
    id: `ov_${Date.now().toString(36)}_${Math.random().toString(36).slice(2, 5)}`,
    kind: "image",
    start,
    end,
    layer: "above_sub",
    fadeSec: 0.25,
    hideCaptions: false,
    mediaFile: chosenFile,
    x: 540,
    y: 960,
    width: 760,
    opacity: 100,
    radius: 18,
    shadowOn: true,
    borderOn: false,
    borderColor: "#f3c84b",
    borderWidth: 4,
    backdropDim: 0,
    backdropColor: "#0a0f1d",
  };
  timedOverlays.push(ov);
  selectedOverlayId = ov.id;
  selectedTargetId = `overlay:${ov.id}`;
  showingOutroPreview = false;
  document.getElementById("nudgeTargetLabel").textContent = "삽입 이미지";
  renderOverlayList();
  renderOverlayEditor();
  renderTimelineMarkers();
  loadMediaList();
  renderCanvas();
  saveDraftState();
  commitHistory();
  showToast(chosenFile ? "이미지 삽입 항목이 추가되었습니다!" : "이미지를 추가했습니다. 내 PC 이미지를 업로드해 주세요.");
}

function selectOverlay(id) {
  selectedOverlayId = id;
  const ov = timedOverlays.find((o) => o.id === id);
  if (ov) {
    selectedTargetId = `overlay:${ov.id}`;
    document.getElementById("nudgeTargetLabel").textContent = ov.kind === "image" ? "삽입 이미지" : "말씀 카드";
    if (videoEl.src && !pinOverlayPreview) seekToSec(ov.start);
  }
  renderOverlayList();
  renderOverlayEditor();
  loadMediaList();
  renderCanvas();
}

function duplicateSelectedOverlay() {
  const ov = timedOverlays.find((o) => o.id === selectedOverlayId);
  if (!ov) return;
  const copy = JSON.parse(JSON.stringify(ov));
  copy.id = `ov_${Date.now().toString(36)}_${Math.random().toString(36).slice(2, 5)}`;
  const dur = Math.max(1, Number(ov.end) - Number(ov.start));
  copy.start = Number((Number(ov.end) + 0.5).toFixed(1));
  copy.end = Number((copy.start + dur).toFixed(1));
  timedOverlays.push(copy);
  selectedOverlayId = copy.id;
  renderOverlayList();
  renderOverlayEditor();
  renderTimelineMarkers();
  renderCanvas();
  saveDraftState();
  commitHistory();
  showToast("삽입 항목을 복제했습니다.");
}

function deleteSelectedOverlay() {
  if (!selectedOverlayId) return;
  timedOverlays = timedOverlays.filter((o) => o.id !== selectedOverlayId);
  selectedOverlayId = timedOverlays[0]?.id || null;
  renderOverlayList();
  renderOverlayEditor();
  renderTimelineMarkers();
  loadMediaList();
  renderCanvas();
  saveDraftState();
  commitHistory();
  showToast("삽입 항목을 삭제했습니다.");
}

function centerSelectedOverlay() {
  const ov = timedOverlays.find((o) => o.id === selectedOverlayId);
  if (!ov) return;
  ov.x = 540;
  if (state.layout === "split" && ov.style === "videoCover") {
    const { topH, winH } = getSplitMetrics();
    ov.y = Math.round(topH + winH / 2);
  } else {
    ov.y = 960;
  }
  renderOverlayEditor();
  renderCanvas();
  saveDraftState();
  commitHistory();
  showToast("정중앙(540, " + ov.y + ")에 맞췄습니다.");
}

function applyImageFit(mode) {
  const ov = timedOverlays.find((o) => o.id === selectedOverlayId);
  if (!ov || ov.kind !== "image") return;
  const img = ensureMediaImageLoaded(ov.mediaFile);
  if (mode === "natural") {
    ov.width = img ? Math.max(120, Math.min(1080, img.naturalWidth)) : 760;
  } else if (mode === "fillWidth") {
    ov.width = 1080;
    ov.x = 540;
  } else if (mode === "coverVideo") {
    const { topH, winH } = state.layout === "split" ? getSplitMetrics() : { topH: 360, winH: 1200 };
    ov.x = 540;
    ov.y = Math.round(topH + winH / 2);
    ov.width = 1080;
  }
  renderOverlayEditor();
  renderCanvas();
  saveDraftState();
  commitHistory();
}

function nudgeOverlayTime(field, delta) {
  const ov = timedOverlays.find((o) => o.id === selectedOverlayId);
  if (!ov) return;
  ov[field] = Math.max(0, Number((Number(ov[field] || 0) + delta).toFixed(1)));
  if (field === "start" && ov.end <= ov.start) ov.end = Number((ov.start + 0.5).toFixed(1));
  if (field === "end" && ov.end <= ov.start) ov.end = Number((ov.start + 0.5).toFixed(1));
  renderOverlayEditor();
  renderOverlayList();
  renderTimelineMarkers();
  renderCanvas();
  saveDraftState();
  scheduleHistory(250);
}

function setOverlayTimeToPlayhead(field) {
  const ov = timedOverlays.find((o) => o.id === selectedOverlayId);
  if (!ov) return;
  const t = videoEl.src ? Number(videoEl.currentTime.toFixed(1)) : Number(state.clipStart || 0);
  ov[field] = Math.max(0, t);
  if (ov.end <= ov.start) ov.end = Number((ov.start + 1.0).toFixed(1));
  renderOverlayEditor();
  renderOverlayList();
  renderTimelineMarkers();
  renderCanvas();
  saveDraftState();
  commitHistory();
}

function wrapOverlayBody(openTag, closeTag) {
  const ov = timedOverlays.find((o) => o.id === selectedOverlayId);
  const ta = document.getElementById("ovBodyText");
  if (!ov || !ta) return;
  const s = ta.selectionStart, e = ta.selectionEnd, v = ta.value;
  if (s === e) {
    ta.value = v.slice(0, s) + openTag + "강조" + closeTag + v.slice(e);
    ta.focus(); ta.setSelectionRange(s + openTag.length, s + openTag.length + 2);
  } else {
    ta.value = v.slice(0, s) + openTag + v.slice(s, e) + closeTag + v.slice(e);
    ta.focus(); ta.setSelectionRange(s, e + openTag.length + closeTag.length);
  }
  ov.bodyText = ta.value;
  renderCanvas();
  saveDraftState();
  commitHistory();
}

function updateInsertCountBadge() {
  const badge = document.getElementById("insertCountBadge");
  if (badge) badge.textContent = timedOverlays.length > 0 ? String(timedOverlays.length) : "";
}

function renderOverlayList() {
  updateInsertCountBadge();
  const list = document.getElementById("overlayList");
  if (!list) return;
  if (!timedOverlays.length) {
    list.innerHTML = '<div class="val-hint">아직 추가된 중간 삽입 항목이 없습니다. 위 버튼으로 추가하세요.</div>';
    return;
  }
  list.innerHTML = "";
  const sorted = [...timedOverlays].sort((a, b) => Number(a.start) - Number(b.start));
  sorted.forEach((ov) => {
    const item = document.createElement("div");
    item.className = "overlay-item" + (ov.id === selectedOverlayId ? " active" : "");
    const isImg = ov.kind === "image";
    const titleTxt = isImg
      ? (ov.mediaFile || "이미지 미선택")
      : (ov.refText || (ov.bodyText || "말씀 카드").replace(/\{[^}]+\}/g, "").split("\n")[0] || "말씀 카드");
    item.innerHTML = `
      <div class="overlay-item-info">
        <div class="overlay-item-title">
          <span class="overlay-kind-badge ${isImg ? "image" : "scripture"}">${isImg ? "이미지" : "말씀"}</span>
          ${escapeHtml(titleTxt)}
        </div>
        <div class="overlay-item-meta">${fmtTime(ov.start)} ~ ${fmtTime(ov.end)} (${Math.max(0.1, ov.end - ov.start).toFixed(1)}s) · ${ov.layer === "below_sub" ? "자막 아래" : "자막 위"}${ov.hideCaptions ? " · 자막 숨김" : ""}</div>
      </div>
      <button class="btn btn-xs btn-danger" type="button" title="삭제">✕</button>`;
    item.onclick = () => selectOverlay(ov.id);
    item.querySelector("button").onclick = (e) => {
      e.stopPropagation();
      selectedOverlayId = ov.id;
      deleteSelectedOverlay();
    };
    list.appendChild(item);
  });
}

function renderOverlayEditor() {
  const card = document.getElementById("overlayEditorCard");
  if (!card) return;
  const ov = timedOverlays.find((o) => o.id === selectedOverlayId);
  if (!ov) {
    card.style.display = "none";
    return;
  }
  card.style.display = "flex";
  const isImg = ov.kind === "image";
  document.getElementById("ovEditorTitle").textContent = isImg ? "🖼 이미지 삽입 설정" : "📖 말씀 카드 설정";
  document.getElementById("ovScriptureFields").style.display = isImg ? "none" : "flex";
  document.getElementById("ovImageFields").style.display = isImg ? "flex" : "none";

  const setV = (id, val) => { const el = document.getElementById(id); if (el && val !== undefined) el.value = val; };
  const setC = (id, val) => { const el = document.getElementById(id); if (el) el.checked = !!val; };
  const setH = (id, txt) => { const el = document.getElementById(id); if (el) el.textContent = txt; };

  setV("ovStart", ov.start); setH("ovStartFmt", fmtTime(ov.start));
  setV("ovEnd", ov.end); setH("ovEndFmt", fmtTime(ov.end));
  setV("ovLayer", ov.layer || "above_sub");
  setV("ovFadeSec", ov.fadeSec ?? 0.25); setH("ovFadeSecVal", `${Number(ov.fadeSec ?? 0.25).toFixed(2)}s`);
  setC("ovHideCaptions", ov.hideCaptions);

  if (!isImg) {
    setV("ovScriptureStyle", ov.style || "full");
    setV("ovRefText", ov.refText || "");
    setV("ovBodyText", ov.bodyText || "");
    setV("ovFont", ov.font || "Noto Serif KR");
    setV("ovFontSize", ov.fontSize || 54); setH("ovFontSizeVal", ov.fontSize || 54);
    setV("ovLineHeight", ov.lineHeight || 1.45); setH("ovLineHeightVal", ov.lineHeight || 1.45);
    setV("ovAlign", ov.align || "center");
    setV("ovBgColor", ov.bgColor || "#101828");
    setV("ovBgOpacity", ov.bgOpacity ?? 95); setH("ovBgOpacityVal", `${ov.bgOpacity ?? 95}%`);
    setV("ovTextColor", ov.textColor || "#f8fafc");
    setV("ovAccentColor", ov.accentColor || "#f3c84b");
    setV("ovX", ov.x ?? 540); setH("ovXVal", ov.x ?? 540);
    setV("ovY", ov.y ?? 960); setH("ovYVal", ov.y ?? 960);
    setV("ovCardWidth", ov.cardWidth ?? 920); setH("ovCardWidthVal", ov.cardWidth ?? 920);
  } else {
    setV("ovImgWidth", ov.width ?? 760); setH("ovImgWidthVal", ov.width ?? 760);
    setV("ovImgOpacity", ov.opacity ?? 100); setH("ovImgOpacityVal", `${ov.opacity ?? 100}%`);
    setV("ovImgRadius", ov.radius ?? 18); setH("ovImgRadiusVal", ov.radius ?? 18);
    setV("ovImgX", ov.x ?? 540); setH("ovImgXVal", ov.x ?? 540);
    setV("ovImgY", ov.y ?? 960); setH("ovImgYVal", ov.y ?? 960);
    setC("ovImgShadowOn", ov.shadowOn !== false);
    setC("ovImgBorderOn", !!ov.borderOn);
    setV("ovImgBorderColor", ov.borderColor || "#f3c84b");
    setV("ovImgBorderWidth", ov.borderWidth ?? 4); setH("ovImgBorderWidthVal", ov.borderWidth ?? 4);
    setV("ovImgBackdropDim", ov.backdropDim ?? 0); setH("ovImgBackdropDimVal", `${ov.backdropDim ?? 0}%`);
    setV("ovImgBackdropColor", ov.backdropColor || "#0a0f1d");
  }
}

function renderTimelineMarkers() {
  const bar = document.getElementById("timelineMarkers");
  if (!bar) return;
  bar.innerHTML = "";
  const s = Number(state.clipStart) || 0;
  const e = Math.max(s + 1, Number(state.clipEnd) || 60);
  const span = e - s;
  timedOverlays.forEach((ov) => {
    const os = Math.max(s, Number(ov.start));
    const oe = Math.min(e, Number(ov.end));
    if (oe <= os) return;
    const el = document.createElement("div");
    el.className = `timeline-marker ${ov.kind === "image" ? "image" : "scripture"}`;
    el.style.left = `${((os - s) / span) * 100}%`;
    el.style.width = `${Math.max(1.5, ((oe - os) / span) * 100)}%`;
    el.title = `${ov.kind === "image" ? "이미지" : "말씀"} (${fmtTime(ov.start)}~${fmtTime(ov.end)})`;
    el.onclick = () => { selectOverlay(ov.id); seekToSec(ov.start); };
    bar.appendChild(el);
  });
}

function bindOverlayEditorControls() {
  const pin = document.getElementById("pinOverlayPreview");
  if (pin) {
    pin.checked = pinOverlayPreview;
    pin.addEventListener("change", () => {
      pinOverlayPreview = pin.checked;
      renderCanvas();
    });
  }

  const bindField = (id, key, isNum = false, isChk = false, extraCb = null) => {
    const el = document.getElementById(id);
    if (!el) return;
    el.addEventListener(isChk || el.tagName === "SELECT" ? "change" : "input", () => {
      const ov = timedOverlays.find((o) => o.id === selectedOverlayId);
      if (!ov) return;
      ov[key] = isChk ? el.checked : (isNum ? Number(el.value) : el.value);
      if (extraCb) extraCb(ov, el.value);
      renderOverlayEditor();
      renderOverlayList();
      renderTimelineMarkers();
      renderCanvas();
      saveDraftState();
      if (isChk || el.tagName === "SELECT") commitHistory();
      else scheduleHistory(300);
    });
  };

  bindField("ovStart", "start", true);
  bindField("ovEnd", "end", true);
  bindField("ovLayer", "layer");
  bindField("ovFadeSec", "fadeSec", true);
  bindField("ovHideCaptions", "hideCaptions", false, true);

  bindField("ovScriptureStyle", "style", false, false, (ov, v) => {
    if (v === "fullWarm") {
      ov.bgColor = "#f5efe2"; ov.textColor = "#1e293b"; ov.accentColor = "#8b5e3c"; ov.bgOpacity = 98;
    } else if (v === "full") {
      ov.bgColor = "#101828"; ov.textColor = "#f8fafc"; ov.accentColor = "#f3c84b"; ov.bgOpacity = 95;
    } else if (v === "banner") {
      ov.bgOpacity = 86;
    }
  });
  bindField("ovRefText", "refText");
  bindField("ovBodyText", "bodyText");
  bindField("ovFont", "font", false, false, () => loadFontsAndRender());
  bindField("ovFontSize", "fontSize", true);
  bindField("ovLineHeight", "lineHeight", true);
  bindField("ovAlign", "align");
  bindField("ovBgColor", "bgColor");
  bindField("ovBgOpacity", "bgOpacity", true);
  bindField("ovTextColor", "textColor");
  bindField("ovAccentColor", "accentColor");
  bindField("ovX", "x", true);
  bindField("ovY", "y", true);
  bindField("ovCardWidth", "cardWidth", true);

  bindField("ovImgWidth", "width", true);
  bindField("ovImgOpacity", "opacity", true);
  bindField("ovImgRadius", "radius", true);
  bindField("ovImgX", "x", true);
  bindField("ovImgY", "y", true);
  bindField("ovImgShadowOn", "shadowOn", false, true);
  bindField("ovImgBorderOn", "borderOn", false, true);
  bindField("ovImgBorderColor", "borderColor");
  bindField("ovImgBorderWidth", "borderWidth", true);
  bindField("ovImgBackdropDim", "backdropDim", true);
  bindField("ovImgBackdropColor", "backdropColor");

  document.querySelectorAll(".it-btn[data-ov-wrap]").forEach((btn) => {
    btn.onclick = () => {
      const [o, c] = btn.dataset.ovWrap.split("|");
      wrapOverlayBody(o, c);
    };
  });
  document.getElementById("stripOvTagsBtn")?.addEventListener("click", () => {
    const ov = timedOverlays.find((o) => o.id === selectedOverlayId);
    const ta = document.getElementById("ovBodyText");
    if (!ov || !ta) return;
    ta.value = ta.value.replace(/\{(\/?(c|big|sm|hl|box|ds|s)?|#[0-9a-fA-F]{3,6})\}/g, "");
    ov.bodyText = ta.value;
    renderCanvas(); saveDraftState(); commitHistory();
  });
}

// ---------- Init ----------
async function init() {
  bindControls();
  bindOverlayEditorControls();
  bindFullRangeSlider();

  // Hydrate active studio mode workspace (sermon | worship | event)
  const ws = loadModeWorkspace(studioMode);
  state = ws.state;
  currentSubs = ws.currentSubs;
  timedOverlays = ws.timedOverlays;
  selectedOverlayId = timedOverlays[0]?.id || null;
  _applyMetaFields(ws.meta);
  const skipChk = document.getElementById("skipAiAnalyze");
  if (skipChk) skipChk.checked = !!ws.skipAi;

  applyModeLabels();
  renderPresetButtons();
  refreshMyPresetsDropdown();
  syncInputsFromState();
  applyVideoStyle();
  renderSubEditor();
  renderOverlayList();
  renderOverlayEditor();
  renderTimelineMarkers();
  renderFullRangeSlider();
  loadLogoImageFromState();
  loadFontsAndRender();
  commitHistory();

  await Promise.all([loadBgmList(), loadLogos(), loadMediaList(), loadRecentJobs(), loadSystemInfo()]);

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
