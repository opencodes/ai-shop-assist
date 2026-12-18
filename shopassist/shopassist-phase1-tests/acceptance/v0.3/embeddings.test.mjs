// v0.3 Embeddings: POST /embed and GET /similar over fixtures/catalogue.json.
// Your service must load the catalogue from CATALOGUE_PATH (default: this pack's fixtures/catalogue.json).
import { describe, it, expect } from 'vitest';
import { get, post, cosine } from '../helpers.mjs';

async function embed(text) {
  const r = await post('/embed', { text });
  expect(r.status).toBe(200);
  return r.json;
}

describe('v0.3 POST /embed', () => {
  it('returns a numeric vector and its dimensions', async () => {
    const e = await embed('Where is my parcel?');
    expect(Array.isArray(e.embedding)).toBe(true);
    expect(e.embedding.length).toBeGreaterThan(100);
    expect(e.dimensions).toBe(e.embedding.length);
    expect(e.embedding.every((x) => typeof x === 'number')).toBe(true);
  });

  it('is deterministic for the same text', async () => {
    const a = await embed('refund policy');
    const b = await embed('refund policy');
    expect(cosine(a.embedding, b.embedding)).toBeGreaterThan(0.999);
  });

  it('puts meaning close together, not spelling', async () => {
    const q = (await embed('I want to return my shoes')).embedding;
    const near = (await embed('How do I send back an item for a refund?')).embedding;
    const far = (await embed('What is the capital of France?')).embedding;
    expect(cosine(q, near)).toBeGreaterThan(cosine(q, far));
  });

  it('rejects missing text with 400', async () => {
    expect((await post('/embed', {})).status).toBe(400);
  });
});

describe('v0.3 GET /similar', () => {
  it('returns k results sorted by score, excluding the product itself', async () => {
    const r = await get('/similar?productId=P001&k=3');
    expect(r.status).toBe(200);
    const res = r.json.results;
    expect(res).toHaveLength(3);
    expect(res.map((x) => x.id)).not.toContain('P001');
    for (let i = 1; i < res.length; i++) expect(res[i - 1].score).toBeGreaterThanOrEqual(res[i].score);
    for (const x of res) { expect(x.score).toBeLessThanOrEqual(1.0001); expect(x.score).toBeGreaterThanOrEqual(-1.0001); }
  });

  it('finds the other running shoes for a running shoe', async () => {
    const r = await get('/similar?productId=P001&k=3');
    const ids = r.json.results.map((x) => x.id);
    expect(ids.some((id) => ['P002', 'P003'].includes(id))).toBe(true);
  });

  it('finds the other kettle for a kettle', async () => {
    const r = await get('/similar?productId=P010&k=2');
    expect(r.json.results.map((x) => x.id)).toContain('P011');
  });

  it('returns 404 for an unknown product', async () => {
    expect((await get('/similar?productId=NOPE&k=3')).status).toBe(404);
  });
});
