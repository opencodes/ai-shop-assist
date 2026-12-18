"""v0.2 lab: a tiny byte-pair-encoding tokenizer in lab/bpe.py.

Required API:
  train(text: str, num_merges: int) -> list[tuple[str, str]]
      Start from single characters. Repeatedly merge the most frequent adjacent
      pair (ties: the pair that appears first in the text). Return merges in order.
  encode(text: str, merges) -> list[str]
      Split into characters, then apply the merges in the order learned.
  decode(tokens: list[str]) -> str
"""
from bpe import train, encode, decode


def test_first_merge_is_most_frequent_pair():
    merges = train("aaabdaaabac", 1)
    assert merges == [("a", "a")]


def test_merges_build_on_each_other():
    merges = train("aaabdaaabac", 3)
    assert len(merges) == 3
    assert merges[0] == ("a", "a")
    # later merges may use earlier merged tokens
    assert any("aa" in pair for pair in merges[1:])


def test_encode_compresses_and_round_trips():
    text = "low lower lowest low low"
    merges = train(text, 10)
    tokens = encode(text, merges)
    assert len(tokens) < len(text)
    assert decode(tokens) == text


def test_unseen_text_still_round_trips():
    merges = train("refund refund refunded", 5)
    text = "return the shoes"
    assert decode(encode(text, merges)) == text


def test_zero_merges_is_characters():
    assert encode("abc", []) == ["a", "b", "c"]
