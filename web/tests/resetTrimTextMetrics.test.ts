import assert from "node:assert/strict";
import { test } from "node:test";
import { TextMetricCache } from "../src/lib/resetTrim/textMetrics";

test("font descriptors and exact Unicode text have separate bounded width entries", () => {
  const cache = new TextMetricCache(2, 1024);
  let calls = 0;
  const measure = () => ++calls;
  assert.equal(cache.width("regular", "é中😀", measure), 1);
  assert.equal(cache.width("regular", "é中😀", measure), 1);
  assert.equal(cache.width("bold", "é中😀", measure), 2);
  assert.equal(cache.width("regular", "different", measure), 3);
  assert.equal(cache.size, 2);
  assert.equal(cache.width("regular", "é中😀", measure), 4);
  cache.width("font", "private".repeat(10000), measure);
  assert.ok(cache.estimatedBytes <= 1024);
  assert.ok(cache.size <= 2);
  cache.width("font", "uncached", measure, false);
  cache.width("font", "uncached", measure, false);
  assert.equal(calls, 7);
  cache.dispose();
  assert.equal(cache.size, 0);
  assert.equal(cache.estimatedBytes, 0);
});

test("loading, loaded-face descriptor changes and disposal invalidate widths", () => {
  class Fonts extends EventTarget {
    status = "loaded";
    faces: FontFace[] = [];
    forEach(callback: (face: FontFace) => void) {
      this.faces.forEach(callback);
    }
  }
  const fonts = new Fonts();
  const prior = Object.getOwnPropertyDescriptor(globalThis, "document");
  const priorDPR = Object.getOwnPropertyDescriptor(
    globalThis,
    "devicePixelRatio",
  );
  Object.defineProperty(globalThis, "devicePixelRatio", {
    configurable: true,
    value: 1,
  });
  Object.defineProperty(globalThis, "document", {
    configurable: true,
    value: { fonts, documentElement: { lang: "en", dir: "ltr" } },
  });
  try {
    let events = 0;
    const cache = new TextMetricCache(10, 2048, () => events++);
    assert.equal(cache.refreshFonts(), true);
    cache.width("font", "label", () => 10);
    fonts.status = "loading";
    fonts.dispatchEvent(new Event("loading"));
    assert.equal(cache.size, 0);
    assert.equal(cache.refreshFonts(), false);
    const face = {
      family: "Face",
      style: "normal",
      weight: "400",
      status: "loaded",
    } as FontFace;
    fonts.faces.push(face);
    fonts.status = "loaded";
    assert.equal(cache.refreshFonts(), true);
    cache.width("font", "label", () => 20);
    face.weight = "700";
    cache.refreshFonts();
    assert.equal(cache.size, 0);
    fonts.dispatchEvent(new Event("loadingdone"));
    assert.equal(events, 2);
    cache.width("font", "zoomed label", () => 30);
    Object.defineProperty(globalThis, "devicePixelRatio", {
      configurable: true,
      value: 2,
    });
    cache.refreshFonts();
    assert.equal(cache.size, 0);
    cache.dispose();
    fonts.dispatchEvent(new Event("loadingerror"));
    assert.equal(events, 2);
  } finally {
    if (prior) Object.defineProperty(globalThis, "document", prior);
    else Reflect.deleteProperty(globalThis, "document");
    if (priorDPR)
      Object.defineProperty(globalThis, "devicePixelRatio", priorDPR);
    else Reflect.deleteProperty(globalThis, "devicePixelRatio");
  }
});
