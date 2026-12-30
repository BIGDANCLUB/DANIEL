// 新しい水無瀬を車の中で試す（MINASE_V8 で VRM を差しかえる）
export async function shots(a) { globalThis.MINASE_V8 = a.vrm; globalThis.MINASE_SILK = a.silk; const m = await import('./lab.mjs'); return m.shots(a) }
