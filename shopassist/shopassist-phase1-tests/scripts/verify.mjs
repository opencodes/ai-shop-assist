// Usage: npm run verify -- v0.3
// Runs every step up to and including the one you name, so earlier steps cannot silently break.
// Node tests need your service running at SHOPASSIST_URL (default http://localhost:3000).
// Python tests import from LAB_DIR (default ../lab, i.e. a "lab" folder beside this pack).
import { spawnSync } from 'node:child_process';
import { existsSync, readdirSync } from 'node:fs';
import { resolve, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const STEPS = ['v0.1', 'v0.2', 'v0.3', 'v0.4', 'v0.5'];
const target = process.argv[2];
if (!STEPS.includes(target)) {
  console.error(`Name a step: ${STEPS.join(', ')}  e.g. npm run verify -- v0.2`);
  process.exit(2);
}
const steps = STEPS.slice(0, STEPS.indexOf(target) + 1);
const labDir = resolve(process.env.LAB_DIR ?? resolve(root, '..', 'lab'));
let failed = [];

for (const step of steps) {
  const dir = resolve(root, 'acceptance', step);
  const files = readdirSync(dir);
  console.log(`\n=== ${step} ===`);
  if (files.some((f) => f.endsWith('.test.mjs'))) {
    const r = spawnSync('npx', ['vitest', 'run', `acceptance/${step}/`], { cwd: root, stdio: 'inherit' });
    if (r.status !== 0) failed.push(`${step} (service)`);
  }
  if (files.some((f) => f.endsWith('.py'))) {
    if (!existsSync(labDir)) { console.error(`LAB_DIR not found: ${labDir}`); failed.push(`${step} (lab)`); continue; }
    const r = spawnSync('python3', ['-m', 'pytest', '-q', dir], {
      cwd: root, stdio: 'inherit', env: { ...process.env, PYTHONPATH: labDir },
    });
    if (r.status !== 0) failed.push(`${step} (lab)`);
  }
}
console.log(failed.length ? `\nFAILED: ${failed.join(', ')}` : `\nAll steps up to ${target} pass. Now write your five lines and send for review.`);
process.exit(failed.length ? 1 : 0);
