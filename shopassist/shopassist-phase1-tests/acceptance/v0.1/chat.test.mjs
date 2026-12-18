// v0.1 Hello service: one Node/TS service, one chat endpoint, Qwen via Ollama.
import { describe, it, expect } from 'vitest';
import { get, post } from '../helpers.mjs';

describe('v0.1 health', () => {
  it('GET /health returns {status:"ok"}', async () => {
    const r = await get('/health');
    expect(r.status).toBe(200);
    expect(r.json).toEqual(expect.objectContaining({ status: 'ok' }));
  });
});

describe('v0.1 POST /chat', () => {
  it('returns a non-empty reply and the model name', async () => {
    const r = await post('/chat', { message: 'Say hello in five words or fewer.' });
    expect(r.status).toBe(200);
    expect(typeof r.json.reply).toBe('string');
    expect(r.json.reply.trim().length).toBeGreaterThan(0);
    expect(typeof r.json.model).toBe('string');
    expect(r.json.model.length).toBeGreaterThan(0);
  });

  it('rejects a missing message with 400 and an error field', async () => {
    const r = await post('/chat', {});
    expect(r.status).toBe(400);
    expect(r.json).toHaveProperty('error');
  });

  it('rejects an empty or non-string message with 400', async () => {
    expect((await post('/chat', { message: '   ' })).status).toBe(400);
    expect((await post('/chat', { message: 42 })).status).toBe(400);
  });

  it('actually uses the model (answer depends on the question)', async () => {
    const r = await post('/chat', { message: 'What is 7 + 5? Reply with the number only.' });
    expect(r.status).toBe(200);
    expect(r.json.reply).toMatch(/12/);
  });
});
