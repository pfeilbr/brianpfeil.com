// The mix itself: where each clip sits, its fades, rendering and encoding.
// layout() and the encoders are pure, so they are tested in Node (mix.test.mjs).

const EPS = 0.002; // keeps a fade-out from starting inside the fade-in (Web Audio refuses overlapping curves)

/**
 * clips: [{ dur, gainDb, xf (seconds into the next clip, or null), match (linear gain) }]
 * settings: { xf, fadeIn, fadeOut }
 * Each crossfade is at most half of either clip, so a clip's fade-in and fade-out never overlap.
 */
export function layout(clips, settings) {
  const n = clips.length;
  const xfs = clips.map((c, i) => {
    if (i === n - 1) return 0;
    const want = c.xf ?? settings.xf;
    return Math.max(0, Math.min(want, c.dur / 2 - EPS, clips[i + 1].dur / 2 - EPS));
  });
  let t = 0;
  const items = clips.map((c, i) => {
    const offset = t;
    t += c.dur - xfs[i];
    const fadeIn = i === 0 ? Math.min(settings.fadeIn, c.dur / 2 - EPS) : xfs[i - 1];
    const fadeOut = i === n - 1 ? Math.min(settings.fadeOut, c.dur / 2 - EPS) : xfs[i];
    const level = Math.pow(10, (c.gainDb || 0) / 20) * (c.match ?? 1);
    return { offset, dur: c.dur, fadeIn: Math.max(0, fadeIn), fadeOut: Math.max(0, fadeOut), xf: xfs[i], level };
  });
  const last = items[n - 1];
  return { items, total: last ? last.offset + last.dur : 0 };
}

/** Gain curve from 0 to 1 (fade in); reversed for a fade out. */
export function curve(kind, n = 512) {
  const out = new Float32Array(n);
  for (let i = 0; i < n; i++) {
    const x = i / (n - 1);
    out[i] = kind === "linear" ? x
      : kind === "scurve" ? (1 - Math.cos(Math.PI * x)) / 2
      : Math.sin((x * Math.PI) / 2); // equal power: sin² + cos² = 1 across the crossfade
  }
  return out;
}

/** RMS of a region, from every 8th frame of every channel. */
export function rms(buffer, start, dur) {
  const sr = buffer.sampleRate;
  const a = Math.floor(start * sr), b = Math.min(buffer.length, Math.floor((start + dur) * sr));
  let sum = 0, n = 0;
  for (let c = 0; c < buffer.numberOfChannels; c++) {
    const d = buffer.getChannelData(c);
    for (let i = a; i < b; i += 8) { sum += d[i] * d[i]; n++; }
  }
  return n ? Math.sqrt(sum / n) : 0;
}

/** Gains that bring every clip to the median RMS, capped at ±12 dB. */
export function matchGains(values) {
  const live = values.filter((v) => v > 1e-5).sort((x, y) => x - y);
  if (!live.length) return values.map(() => 1);
  const target = live[Math.floor(live.length / 2)];
  return values.map((v) => (v > 1e-5 ? Math.min(3.98, Math.max(0.251, target / v)) : 1));
}

/**
 * Render resolved clips ([{ buffer, start, dur, gainDb, xf, match }]) to a stereo AudioBuffer.
 */
export async function render(clips, settings, sampleRate = 44100) {
  const { items, total } = layout(clips, settings);
  const ctx = new OfflineAudioContext(2, Math.max(1, Math.ceil(total * sampleRate)), sampleRate);
  const up = curve(settings.curve);
  const down = up.slice().reverse();
  const scaled = (c, k) => c.map((v) => v * k);
  items.forEach((it, i) => {
    const src = ctx.createBufferSource();
    src.buffer = clips[i].buffer;
    const g = ctx.createGain();
    g.gain.value = it.fadeIn > EPS ? 0 : it.level;
    if (it.fadeIn > EPS) g.gain.setValueCurveAtTime(scaled(up, it.level), it.offset, it.fadeIn);
    if (it.fadeOut > EPS) g.gain.setValueCurveAtTime(scaled(down, it.level), it.offset + it.dur - it.fadeOut, it.fadeOut);
    src.connect(g).connect(ctx.destination);
    src.start(it.offset, clips[i].start, it.dur);
  });
  const out = await ctx.startRendering();
  return { buffer: out, items, total };
}

export function peak(buffer) {
  let p = 0;
  for (let c = 0; c < buffer.numberOfChannels; c++) {
    const d = buffer.getChannelData(c);
    for (let i = 0; i < d.length; i++) { const v = Math.abs(d[i]); if (v > p) p = v; }
  }
  return p;
}

export function scale(buffer, k) {
  for (let c = 0; c < buffer.numberOfChannels; c++) {
    const d = buffer.getChannelData(c);
    for (let i = 0; i < d.length; i++) d[i] *= k;
  }
}

const toI16 = (v) => (v <= -1 ? -32768 : v >= 1 ? 32767 : Math.round(v * 32767));

/** channels: Float32Array per channel. 16-bit PCM WAV. */
export function encodeWav(channels, sampleRate) {
  const nc = channels.length, len = channels[0].length;
  const data = len * nc * 2;
  const buf = new ArrayBuffer(44 + data);
  const v = new DataView(buf);
  const str = (o, s) => [...s].forEach((ch, i) => v.setUint8(o + i, ch.charCodeAt(0)));
  str(0, "RIFF"); v.setUint32(4, 36 + data, true); str(8, "WAVE");
  str(12, "fmt "); v.setUint32(16, 16, true); v.setUint16(20, 1, true); v.setUint16(22, nc, true);
  v.setUint32(24, sampleRate, true); v.setUint32(28, sampleRate * nc * 2, true);
  v.setUint16(32, nc * 2, true); v.setUint16(34, 16, true);
  str(36, "data"); v.setUint32(40, data, true);
  let o = 44;
  for (let i = 0; i < len; i++) for (let c = 0; c < nc; c++, o += 2) v.setInt16(o, toI16(channels[c][i]), true);
  return new Blob([buf], { type: "audio/wav" });
}

/** MP3 via lamejs (global `lamejs`, loaded on demand). Yields so the page can show progress. */
export async function encodeMp3(channels, sampleRate, kbps, onProgress = () => {}) {
  const lame = globalThis.lamejs;
  const nc = Math.min(2, channels.length);
  const enc = new lame.Mp3Encoder(nc, sampleRate, kbps);
  const len = channels[0].length;
  const block = 1152 * 20;
  const parts = [];
  const l = new Int16Array(block), r = new Int16Array(block);
  for (let i = 0; i < len; i += block) {
    const n = Math.min(block, len - i);
    for (let j = 0; j < n; j++) {
      l[j] = toI16(channels[0][i + j]);
      if (nc > 1) r[j] = toI16(channels[1][i + j]);
    }
    const out = nc > 1 ? enc.encodeBuffer(l.subarray(0, n), r.subarray(0, n)) : enc.encodeBuffer(l.subarray(0, n));
    if (out.length) parts.push(out);
    if ((i / block) % 10 === 0) { onProgress(i / len); await new Promise((res) => setTimeout(res, 0)); }
  }
  const end = enc.flush();
  if (end.length) parts.push(end);
  onProgress(1);
  return new Blob(parts, { type: "audio/mpeg" });
}
