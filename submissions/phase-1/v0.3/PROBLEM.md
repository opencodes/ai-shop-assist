# v0.3 Problem statement: Embeddings and similar products

**Week 3 · Phase 1 · Tag when done: `v0.3`**

## Goal
Turn text into vectors with the BGE embedding model, and find similar products using cosine similarity that you implement yourself. You will learn what an embedding is and why "return my shoes" lands near "send back an item". This is the foundation of retrieval in Phase 2.

## Part A: service (`shopassist/apps/api/`)
1. `POST /embed` with `{ "text": "..." }` calls Ollama's `POST /api/embed` with the BGE model and returns:
   ```json
   { "embedding": [0.012, -0.034, ...], "dimensions": 1024 }
   ```
   A missing or non-string `text` returns `400`.
2. On start-up, load the catalogue from the path in `CATALOGUE_PATH` (use `shopassist-phase1-tests/fixtures/catalogue.json`). Embed `name + " " + description` for each product and keep the vectors in memory.
3. `GET /similar?productId=P001&k=3` returns the `k` most similar *other* products:
   ```json
   { "results": [ { "id": "P002", "score": 0.83 }, ... ] }
   ```
   Sort by score, highest first, and leave out the product itself. An unknown `productId` returns `404`.
4. Compute cosine similarity in your own TypeScript function. Don't use a vector library.

## Part B: Python lab (`shopassist/lab/vectors.py`)
Write `dot(a, b)`, `norm(a)` and `cosine(a, b)` for plain Python lists, without NumPy. Raise `ValueError` if the lengths differ.

## Constraints
- No pgvector or database yet. That's Phase 2, where you will compare your results with it.
- The embedding model is BGE (`bge-m3` or the one you already use), not Qwen.

## Acceptance tests
`acceptance/v0.3/embeddings.test.mjs` and `acceptance/v0.3/test_vectors.py`. Run `npm run verify -- v0.3`.

## Be ready to explain
- Compute the cosine of [1, 2] and [2, 4] by hand. Why does length not matter?
- Why can't you use the chat model's output text to find similar products?
- What happens to start-up time with 1 million products, and how would you fix it? (One sentence. Phase 2 answers it properly.)

## Hints
- Print the top 3 for a few products and check whether they make sense to a human.
- Embeddings for the same text should be identical. If they aren't, check what you are sending.
