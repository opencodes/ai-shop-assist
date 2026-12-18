"""v0.4 lab: scaled dot-product attention in NumPy, in lab/attention.py.

Required API:
  softmax(x, axis=-1)                       numerically stable
  causal_mask(n) -> (n, n) bool array       True where position i may attend to j (j <= i)
  attention(Q, K, V, mask=None) -> (output, weights)
      weights = softmax(Q K^T / sqrt(d_k)), masked positions get weight 0
"""
import numpy as np
from attention import softmax, causal_mask, attention


def test_softmax_sums_to_one_and_is_stable():
    x = np.array([[1000.0, 1001.0, 1002.0]])
    s = softmax(x)
    assert np.allclose(s.sum(axis=-1), 1.0)
    assert not np.isnan(s).any()
    assert np.allclose(s, softmax(np.array([[0.0, 1.0, 2.0]])))


def test_causal_mask_shape_and_values():
    m = causal_mask(3)
    assert m.shape == (3, 3)
    assert m.dtype == bool
    assert (m == np.array([[1, 0, 0], [1, 1, 0], [1, 1, 1]], dtype=bool)).all()


def test_attention_matches_reference():
    rng = np.random.default_rng(0)
    Q, K, V = rng.normal(size=(4, 8)), rng.normal(size=(4, 8)), rng.normal(size=(4, 5))
    out, w = attention(Q, K, V)
    scores = Q @ K.T / np.sqrt(8)
    ref_w = np.exp(scores - scores.max(-1, keepdims=True))
    ref_w /= ref_w.sum(-1, keepdims=True)
    assert out.shape == (4, 5) and w.shape == (4, 4)
    assert np.allclose(w, ref_w)
    assert np.allclose(out, ref_w @ V)


def test_causal_attention_never_looks_ahead():
    rng = np.random.default_rng(1)
    Q, K, V = rng.normal(size=(5, 4)), rng.normal(size=(5, 4)), rng.normal(size=(5, 3))
    _, w = attention(Q, K, V, mask=causal_mask(5))
    assert np.allclose(np.triu(w, k=1), 0.0)
    assert np.allclose(w.sum(-1), 1.0)
    # first token can only attend to itself
    assert np.isclose(w[0, 0], 1.0)


def test_identical_keys_give_uniform_weights():
    Q = np.ones((2, 4))
    K = np.ones((3, 4))
    V = np.arange(9, dtype=float).reshape(3, 3)
    out, w = attention(Q, K, V)
    assert np.allclose(w, 1 / 3)
    assert np.allclose(out, V.mean(axis=0))
