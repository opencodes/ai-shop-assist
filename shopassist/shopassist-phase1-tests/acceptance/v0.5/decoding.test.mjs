// v0.5 Decoding controls on /chat: temperature, topP, topK, seed.
import { describe, it, expect } from 'vitest';
import { post } from '../helpers.mjs';

const Q = 'Write one short sentence about a delivery van.';

describe('v0.5 decoding options', () => {
  it('temperature 0 with a fixed seed is repeatable', async () => {
    const opts = { temperature: 0, seed: 42 };
    const a = await post('/chat', { message: Q, options: opts });
    const b = await post('/chat', { message: Q, options: opts });
    expect(a.status).toBe(200);
    expect(a.json.reply).toBe(b.json.reply);
  });

  it('echoes the options it used', async () => {
    const r = await post('/chat', { message: Q, options: { temperature: 0.7, topP: 0.9, topK: 40, seed: 1 } });
    expect(r.status).toBe(200);
    expect(r.json.options).toEqual(expect.objectContaining({ temperature: 0.7, topP: 0.9, topK: 40, seed: 1 }));
  });

  it('high temperature without a seed produces variety', async () => {
    const replies = new Set();
    for (let i = 0; i < 4; i++) {
      const r = await post('/chat', { message: Q, options: { temperature: 1.5 } });
      replies.add(r.json.reply);
    }
    expect(replies.size).toBeGreaterThan(1);
  });

  it('rejects invalid options with 400', async () => {
    expect((await post('/chat', { message: Q, options: { temperature: -1 } })).status).toBe(400);
    expect((await post('/chat', { message: Q, options: { temperature: 3 } })).status).toBe(400);
    expect((await post('/chat', { message: Q, options: { topP: 0 } })).status).toBe(400);
    expect((await post('/chat', { message: Q, options: { topP: 1.5 } })).status).toBe(400);
    expect((await post('/chat', { message: Q, options: { topK: 0 } })).status).toBe(400);
  });
});
