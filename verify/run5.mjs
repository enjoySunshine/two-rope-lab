// Standalone re-implementation using src/lcg.js and src/jiggle.js semantics,
// src/link.js force, and src/simulation.js tick (alpha + velocity decay).
import lcg from "../src/lcg.js";
import jiggle from "../src/jiggle.js";

const alphaMin = 0.001;
const alphaDecay = 1 - Math.pow(alphaMin, 1 / 300);
const velocityDecay = 0.6; // position update does v *= 0.6 then x += v

const nodes = [
  { index: 0, x: 0,  y: 0,  vx: 0, vy: 0 },
  { index: 1, x: 10, y: 40, vx: 0, vy: 0 },
  { index: 2, x: 80, y: 10, vx: 0, vy: 0 },
];

// link 0: 0 -> 1, distance 25 ; link 1: 1 -> 2, distance 55 ; strength 1 both
const links = [
  { source: nodes[0], target: nodes[1], distance: 25, strength: 1 },
  { source: nodes[1], target: nodes[2], distance: 55, strength: 1 },
];

// link.js initialize():
const count = [0, 0, 0];
for (const l of links) {
  count[l.source.index]++;
  count[l.target.index]++;
}
const bias = links.map(l => count[l.source.index] / (count[l.source.index] + count[l.target.index]));
const random = lcg();

function linkForce(alpha) {
  for (const l of links) {
    const s = l.source, t = l.target;
    let x = t.x + t.vx - s.x - s.vx || jiggle(random);
    let y = t.y + t.vy - s.y - s.vy || jiggle(random);
    const len = Math.sqrt(x * x + y * y);
    const k = (len - l.distance) / len * alpha * l.strength;
    x *= k; y *= k;
    const i = links.indexOf(l);
    const b = bias[i];
    t.vx -= x * b;
    t.vy -= y * b;
    s.vx += x * (1 - b);
    s.vy += y * (1 - b);
  }
}

function dist(a, b) {
  return Math.hypot(a.x - b.x, a.y - b.y);
}

console.log("bias:", bias, "alphaDecay:", alphaDecay);
console.log("step 0:", nodes.map(n => `${n.x.toFixed(4)},${n.y.toFixed(4)}`).join(" | "),
  "L1:", dist(nodes[0], nodes[1]).toFixed(4), "L2:", dist(nodes[1], nodes[2]).toFixed(4));

let alpha = 1;
for (let step = 1; step <= 5; step++) {
  alpha += (0 - alpha) * alphaDecay;
  linkForce(alpha);
  for (const n of nodes) {
    n.x += n.vx *= velocityDecay;
    n.y += n.vy *= velocityDecay;
  }
  console.log(`step ${step} (alpha=${alpha.toFixed(6)}):`,
    nodes.map(n => `${n.x.toFixed(4)},${n.y.toFixed(4)}`).join(" | "),
    "L1:", dist(nodes[0], nodes[1]).toFixed(4), "L2:", dist(nodes[1], nodes[2]).toFixed(4));
}
