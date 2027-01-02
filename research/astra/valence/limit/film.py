"""Repeat the held sheet number 6 of 144 dots from its seed and keep a network every half million steps up to 12 million."""
import json

import numpy as np

from fates import HERE, LOOK, T


def main():
    from emergence.compute import full_speed
    full_speed()
    from emergence import fast_growth
    from foam import State, torus
    import run_exp075 as study
    first, later = np.random.SeedSequence([98002, 144, False, 6]).spawn(2)
    net = study.Growth(144, first, later, True)
    net.A = torus(12, 12).astype(net.A.dtype)
    net.S = (1-2*State(net.A).side).astype(np.int8)[None]
    net.A2, net.adj, net.deg, net.k, net.k2, net.c = net.law._compute_full_state(net.A)
    frames, bent = [], []

    def keep(step):
        frames.append(dict(step=step, spins=net.S[0].tolist(), edges=[[int(a), int(b), round(float(net.k[a, b]), 6)] for a, b in np.argwhere(np.triu(net.A))]))
    keep(0)
    for look in range(1, 121):
        net.k2, net.c, _, _, net.rng = fast_growth.run(net.S, net.A, net.A2, net.adj, net.deg, net.k, net.k2, net.c, -3., 10., 7.5, 2., T, LOOK, .005, .96, np.uint64(net.rng))
        bent.append(net.bent())
        if look % 5 == 0:
            keep(look*LOOK)
    with np.load(HERE/"fates/144_sheet_6.npz") as z:
        assert np.array_equal(z["bent"][:120], np.array(bent, np.float32))
    (HERE/"film.json").write_text(json.dumps(dict(n=144, T=T, frames=frames), separators=(",", ":"))+"\n", encoding="utf-8")


if __name__ == "__main__":
    main()
