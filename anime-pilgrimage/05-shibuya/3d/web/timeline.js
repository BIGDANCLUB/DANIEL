// First stills of the real Shibuya (the film's route follows once the look is settled).
export function buildTimeline() {
  const S = [['crossing', { x: 2, z: -2, y: 17, heading: 335, pitch: 27, dist: 88, fov: 50, clock: 9 }], ['low', { x: 8, z: -12, y: 22, heading: 340, pitch: 12, dist: 62, fov: 56, clear: 2, clock: 7 }], ['tower', { x: 120, z: 120, y: 95, heading: 55, pitch: 9, dist: 480, fov: 44 }], ['aerial', { x: 40, z: 40, y: 60, heading: 318, pitch: 24, dist: 620, fov: 44 }], ['forest', { x: 380, z: -1080, y: 40, heading: 330, pitch: 17, dist: 520, fov: 46 }], ['shinjuku', { x: -960, z: -3430, y: 95, heading: 318, pitch: 13, dist: 760, fov: 42 }]];
  const frame = t => { const [n, c] = S[Math.min(S.length - 1, Math.max(0, Math.floor(t)))]; return { t, cam: { region: 'shibuya', look: globalThis.FILM_LOOK, ...c }, ui: {}, pins: [], sub: '' }; };
  return { duration: S.length, stills: S.map(([n], i) => [n, i + .5]), frame, cards: [], legs: () => [] };
}
