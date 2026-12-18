"""v0.5 lab: decoding strategies in lab/sampler.py.

Required API (logits: 1-D numpy array, rng: numpy Generator):
  greedy(logits) -> int
  apply_temperature(logits, t) -> probabilities (t > 0)
  top_k_filter(probs, k) -> probabilities, renormalised, only the k largest non-zero
  top_p_filter(probs, p) -> probabilities, renormalised; keep the smallest set of
                            most likely tokens whose cumulative probability >= p
  sample(logits, rng, temperature=1.0, top_k=None, top_p=None) -> int
      temperature == 0 means greedy.
"""
import numpy as np
import pytest
from sampler import greedy, apply_temperature, top_k_filter, top_p_filter, sample

LOGITS = np.array([2.0, 1.0, 0.5, -1.0, 3.0])


def test_greedy_picks_largest():
    assert greedy(LOGITS) == 4


def test_temperature_one_is_softmax():
    p = apply_temperature(LOGITS, 1.0)
    ref = np.exp(LOGITS - LOGITS.max()); ref /= ref.sum()
    assert np.allclose(p, ref)


def test_low_temperature_sharpens_high_flattens():
    cold, warm = apply_temperature(LOGITS, 0.2), apply_temperature(LOGITS, 5.0)
    assert cold.max() > apply_temperature(LOGITS, 1.0).max() > warm.max()


def test_top_k_keeps_k():
    p = top_k_filter(apply_temperature(LOGITS, 1.0), 2)
    assert np.count_nonzero(p) == 2
    assert set(np.nonzero(p)[0]) == {4, 0}
    assert np.isclose(p.sum(), 1.0)


def test_top_p_keeps_nucleus():
    probs = np.array([0.5, 0.3, 0.15, 0.05])
    p = top_p_filter(probs, 0.8)
    assert set(np.nonzero(p)[0]) == {0, 1}
    assert np.allclose(p[:2], [0.5 / 0.8, 0.3 / 0.8])


def test_temperature_zero_is_greedy():
    rng = np.random.default_rng(0)
    assert all(sample(LOGITS, rng, temperature=0) == 4 for _ in range(20))


def test_sampling_follows_distribution():
    rng = np.random.default_rng(42)
    draws = [sample(LOGITS, rng, temperature=1.0) for _ in range(5000)]
    freq = np.bincount(draws, minlength=5) / 5000
    assert np.allclose(freq, apply_temperature(LOGITS, 1.0), atol=0.03)


def test_same_seed_same_result():
    a = [sample(LOGITS, np.random.default_rng(7), temperature=1.2, top_p=0.9) for _ in range(5)]
    b = [sample(LOGITS, np.random.default_rng(7), temperature=1.2, top_p=0.9) for _ in range(5)]
    assert a == b
