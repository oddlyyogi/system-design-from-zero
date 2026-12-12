import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "app"))
from codes import ALPHABET, decode, encode, random_code


def test_round_trip():
    for n in [0, 1, 61, 62, 3843, 3844, 62**7 - 1]:
        assert decode(encode(n)) == n


def test_known_values():
    assert encode(61) == "Z"
    assert encode(62) == "10"
    assert len(encode(62**7 - 1)) == 7


def test_random_code():
    code = random_code()
    assert len(code) == 7
    assert all(ch in ALPHABET for ch in code)
    assert random_code() != random_code()
