# How heavy can a star get, whatever it's made of?

Astronomers call a dark object a black hole when it's too heavy to be anything else. The limit they use, [3.2 Suns](https://doi.org/10.1103/PhysRevLett.32.324) in the classic 1974 paper and 4.1 under the density used below, assumes that the star is a fluid. Solids and other matter can push harder sideways than outwards, so the limit doesn't cover them.

For those, the general limit dates from a [1978 review by Hartle](https://doi.org/10.1016/0370-1573(78)90140-0): 8.26 Suns if the star is nowhere thinner than an atomic nucleus. It uses nothing but "it isn't a black hole yet".

We prove two things, for a round star that doesn't spin:

1. **The limit is lower: 7.31 Suns.** It holds for any matter at all, mixed in any way, as long as no pressure is larger than the energy density and nothing pulls inwards along the radius.
2. **It can hardly be improved.** One explicit star meets the same conditions and weighs 7.29 Suns.

**[Read the paper (PDF, 5 pages)](mass.pdf)** · [source](mass.tex)

<p align="center"><img src="figure.png" width="720" alt="left: the heaviest star, with constant density and falling radial pressure. right: the 1978 limit, the new limit and the fluid limit for different densities"></p>

The numbers above are for a least density of 2.7 × 10¹⁴ g/cm³. For another density ρ₀, the limit is 0.542 · c³/√(4πG³ρ₀), and the explicit star reaches 0.540058 in the same units. The 1978 limit is 0.6124. Combining it with a [2007 result](https://arxiv.org/abs/0707.3632) gives 0.5787, a step nobody seems to have written down.

## Check it

The proof draws one surface, made from [21 coefficients](mass_fence.json), in a space of three numbers that describe the star at each depth. A star that is too heavy would have to cross it. At every point of the surface, Einstein's equations push the star back, whatever the matter does.

| program | numbers | result |
|---|---|---|
| [`check_mass.py`](check_mass.py) | 64-bit, always rounded outwards | no star crosses, 102,869 boxes |
| [`check_mass_exact.py`](check_mass_exact.py) | whole numbers only | no star crosses, 104,910 boxes |
| [`uniform_star.py`](uniform_star.py) | fractions only | the explicit star's mass lies between 0.540058 and 0.540059 |

```sh
pip install numpy sympy
python check_mass.py
python check_mass_exact.py
python uniform_star.py
python -m unittest test_mass
```

Each takes under a minute. The tests re-derive the formulas from Einstein's equations, try 200,000 random states of matter and 1,500 random stars against the surface, and make sure that wrong surfaces are refused. [`find_mass_fence.py`](find_mass_fence.py) shows how the surface was found.

## Not proved, only computed

[`search_solids.rs`](search_solids.rs) looks for heavy stars made of a real kind of solid, one in which no wave is faster than light.

- It reaches 0.539, so that extra rule barely lowers the limit.
- If the star must also be stable against being squeezed, it still reaches 0.425. That's 5.7 Suns, 40% above the fluid limit.

## What this is not

- **Not a claim that such stars exist.** No known material is this stiff. The crust of a neutron star is solid, but far too soft to matter here.
- **Not for spinning or lopsided stars.**
- **Not for the thin outer layers.** The limit is on the part at or above the chosen density.
- **Not yet reviewed** by anyone outside this repo.
