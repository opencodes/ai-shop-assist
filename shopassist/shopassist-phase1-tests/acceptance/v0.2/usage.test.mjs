// v0.2 Token and latency meter: every /chat response reports usage.
import { describe, it, expect } from 'vitest';
import { post } from '../helpers.mjs';

describe('v0.2 usage on /chat', () => {
  it('reports prompt, completion and total tokens plus latency', async () => {
    const r = await post('/chat', { message: 'Name one colour.' });
    expect(r.status).toBe(200);
    const u = r.json.usage;
    expect(Number.isInteger(u.promptTokens)).toBe(true);
    expect(Number.isInteger(u.completionTokens)).toBe(true);
    expect(u.promptTokens).toBeGreaterThan(0);
    expect(u.completionTokens).toBeGreaterThan(0);
    expect(u.totalTokens).toBe(u.promptTokens + u.completionTokens);
    expect(typeof r.json.latencyMs).toBe('number');
    expect(r.json.latencyMs).toBeGreaterThan(0);
  });

  it('a longer prompt costs more prompt tokens', async () => {
    const short = await post('/chat', { message: 'Hi. Reply with OK.' });
    const long = await post('/chat', {
      message: 'Hi. ' + 'I am asking about my order and the delivery date and the refund policy. '.repeat(10) + 'Reply with OK.',
    });
    expect(long.json.usage.promptTokens).toBeGreaterThan(short.json.usage.promptTokens + 50);
  });
});
