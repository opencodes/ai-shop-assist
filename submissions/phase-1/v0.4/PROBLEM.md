# v0.4 Problem statement: Attention from scratch

**Week 4 · Phase 1 · Tag when done: `v0.4` · Lab only, the service does not change**

## Goal
Implement scaled dot-product attention, the core of every transformer, in NumPy. You will learn how a token like "it" pulls meaning from "parcel", and why a causal mask makes next-token prediction possible.

## Python lab (`shopassist/lab/attention.py`)
1. `softmax(x, axis=-1)`: numerically stable, so subtract the max before `exp`. It must not return `nan` for inputs like `[1000, 1001, 1002]`.
2. `causal_mask(n)`: an `n × n` boolean array that is `True` where position `i` may attend to position `j`, meaning `j <= i`.
3. `attention(Q, K, V, mask=None)` returns `(output, weights)`, where
   ```
   weights = softmax(Q @ K.T / sqrt(d_k))   (masked positions get weight 0)
   output  = weights @ V
   ```

## Constraints
- NumPy only, no PyTorch, no copying a reference implementation.
- Write the shapes of Q, K, V, weights and output as comments in your code.

## Also this week
Follow Karpathy's "Let's build GPT: from scratch, in code, spelled out" up to and including self-attention. In `reflection.md`, note one thing his version does that yours doesn't.

## Acceptance tests
`acceptance/v0.4/test_attention.py`. Run `npm run verify -- v0.4`.

## Be ready to explain
- What are Q, K and V, in one sentence each?
- Why divide by √d_k? What happens without it?
- Why must a language model use a causal mask during training?

## Hints
- Use `np.where(mask, scores, -np.inf)` before the softmax.
- Test with tiny matrices you can check by hand (2 tokens, dimension 2).
