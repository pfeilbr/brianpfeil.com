// Unit tests for /mixer/'s pure parts: clip layout, fade curves, loudness
// matching, WAV encoding, and YouTube link parsing / share links.
//   node --test tools/mixer/mixer.test.mjs
import test from "node:test";
import assert from "node:assert/strict";
import { layout, curve, matchGains, encodeWav } from "../../static/mixer/mix.js";
import { fmt, parseTime } from "../../static/mixer/util.js";
import { videoId, parseLine, encodeMix, decodeMix } from "../../static/mixer/live.js";

const S = { xf: 4, fadeIn: 0.5, fadeOut: 2 };
const near = (a, b, eps = 0.01) => assert.ok(Math.abs(a - b) < eps, `${a} ≉ ${b}`);

test("clips overlap by the crossfade", () => {
  const { items, total } = layout([{ dur: 30 }, { dur: 20 }, { dur: 25 }], S);
  assert.deepEqual(items.map((i) => i.offset), [0, 26, 42]);
  near(total, 67);
  near(items[0].fadeIn, 0.5);
  near(items[1].fadeIn, 4);
  near(items[2].fadeOut, 2);
});

test("a crossfade never exceeds half of either clip", () => {
  const { items } = layout([{ dur: 30 }, { dur: 3 }, { dur: 30 }], { ...S, xf: 10 });
  assert.ok(items[0].xf < 1.5 && items[1].xf < 1.5);
  for (const it of items) assert.ok(it.fadeIn + it.fadeOut <= it.dur, "fades overlap");
});

test("per-clip crossfade overrides the default; gain is in dB", () => {
  const { items } = layout([{ dur: 30, xf: 1, gainDb: -6 }, { dur: 30 }], S);
  near(items[1].offset, 29);
  near(items[0].level, 0.501);
});

test("single clip and empty list", () => {
  assert.equal(layout([], S).total, 0);
  const { items, total } = layout([{ dur: 10 }], S);
  assert.equal(total, 10);
  assert.equal(items[0].xf, 0);
});

test("equal-power curve keeps constant power", () => {
  const up = curve("equal", 101);
  for (let i = 0; i < 101; i++) near(up[i] ** 2 + up[100 - i] ** 2, 1, 1e-6);
  assert.equal(curve("linear", 3)[1], 0.5);
  near(curve("scurve", 3)[1], 0.5);
});

test("loudness matching goes to the median and is capped", () => {
  const g = matchGains([0.1, 0.2, 0.4, 0]);
  near(g[1], 1);
  near(g[0], 2);
  near(g[2], 0.5);
  assert.equal(g[3], 1); // silence is left alone
  assert.ok(matchGains([0.001, 0.5, 0.5])[0] <= 3.99);
});

test("WAV header and samples", async () => {
  const l = new Float32Array([0, 1, -1, 0.5]), r = new Float32Array([0, -1, 1, 2]);
  const buf = new DataView(await encodeWav([l, r], 48000).arrayBuffer());
  assert.equal(buf.byteLength, 44 + 4 * 2 * 2);
  assert.equal(buf.getUint32(24, true), 48000);
  assert.equal(buf.getUint16(22, true), 2);
  assert.equal(buf.getInt16(44 + 4, true), 32767);
  assert.equal(buf.getInt16(44 + 6, true), -32768);
  assert.equal(buf.getInt16(44 + 14, true), 32767); // clipped, not wrapped
});

test("time formatting and parsing", () => {
  assert.equal(fmt(65.25), "1:05.3");
  assert.equal(fmt(65.9, true), "1:05");
  assert.equal(parseTime("1:05.5"), 65.5);
  assert.equal(parseTime("90"), 90);
  assert.equal(parseTime("1m30s"), 90);
  assert.equal(parseTime(""), null);
  assert.ok(Number.isNaN(parseTime("abc")));
});

test("YouTube and YouTube Music links", () => {
  const id = "dQw4w9WgXcQ";
  for (const u of [
    `https://music.youtube.com/watch?v=${id}&si=xyz`,
    `https://www.youtube.com/watch?v=${id}&list=PL1`,
    `https://youtu.be/${id}?t=10`,
    `youtube.com/shorts/${id}`,
    `https://www.youtube.com/embed/${id}`,
    id,
  ]) assert.equal(videoId(u), id, u);
  assert.equal(videoId("https://example.com/watch?v=dQw4w9WgXcQ"), null);
  assert.deepEqual(parseLine(`https://music.youtube.com/watch?v=${id} 1:05 2:30`), { id, start: 65, end: 150 });
  assert.deepEqual(parseLine(`https://youtu.be/${id}?t=45`), { id, start: 45, end: null });
  assert.equal(parseLine("not a link"), null);
});

test("share links round-trip, titles included", () => {
  const rows = [{ id: "dQw4w9WgXcQ", start: 5, end: 60, title: "Ünïcode — 歌" }, { id: "aaaaaaaaaaa", start: 0, end: null, title: "" }];
  const back = decodeMix(encodeMix(rows, 7.5));
  assert.equal(back.xf, 7.5);
  assert.deepEqual(back.rows, rows);
  assert.ok(!/[+/=]/.test(encodeMix(rows, 7.5)), "URL-safe");
});
