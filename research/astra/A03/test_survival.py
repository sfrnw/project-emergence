from fractions import Fraction
from math import comb

from survival import coefficients, complete_five, lift, three_sites


def test_product_cases():
    assert complete_five() == coefficients(20, 2)
    assert lift(three_sites(), 144) == lift(three_sites(True), 144) == coefficients(144, 3)


def test_aligned_correction():
    delta = [x-y for x, y in zip(lift(three_sites(True, True), 144), coefficients(144, 3))]
    # q (1-q)^2 (1-2p)^2 in the unnormalized mass generating polynomial.
    # This is z (1-z)^2 (1+z+z^2)^2 (1+z)^136.
    expected = [sum(comb(136, m-1-i-j-k)*a for i, a in enumerate([1, -2, 1])
                    for j in range(3) for k in range(3) if 0 <= m-1-i-j-k <= 136)
                for m in range(145)]
    assert delta == expected
    assert delta[1] == 1
    assert Fraction(sum(x*3**(144-m) for m, x in enumerate(delta)), 4**144) == Fraction(507, 16384)
