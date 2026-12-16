import assert from "node:assert/strict";
import test from "node:test";
import { calculateROI } from "../app/static/roi.js";

const example = { minutes: 5, runs: 5, users: 1, rate: 40, build: 8, monthly: 1 };

test("the default scenario breaks even after a year", () => {
  assert.deepEqual(calculateROI(example), { gross: 20, net: 8, value: 0, payback: 12 });
});

test("time saved scales with users while build and maintenance stay fixed", () => {
  assert.deepEqual(calculateROI({ ...example, users: 20 }), {
    gross: 400, net: 388, value: 15200, payback: 96 / 388,
  });
});

test("no payback if maintenance absorbs the savings", () => {
  assert.deepEqual(calculateROI({ ...example, monthly: 2 }), {
    gross: 20, net: -4, value: -480, payback: null,
  });
  assert.equal(calculateROI({ ...example, minutes: 0.3, monthly: 0.1 }).payback, null);
});

test("zero development hours give immediate payback for a time-saving project", () => {
  assert.equal(calculateROI({ ...example, build: 0, rate: 0 }).payback, 0);
});

test("reject missing, negative, fractional user counts and overflow", () => {
  for (const change of [{ users: 0 }, { users: 1.5 }, { runs: NaN }, { minutes: -1 },
    { rate: undefined }, { minutes: Number.MAX_VALUE }]) {
    assert.equal(calculateROI({ ...example, ...change }), null);
  }
});
