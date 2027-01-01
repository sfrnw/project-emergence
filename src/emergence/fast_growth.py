"""The growth law of EXP-048 with fixed signs, computed faster along the very same path.

Every move draws the same random numbers in the same order as run_exp048._run_stage_numba with spin_picks = 0,
wolff_every = 0 and one layer of signs. Three shortcuts save time and change no decision.

1. The number that decides acceptance is looked up before the curvature. Once the energy can no longer fall
   below the level it allows, the move is rejected. The bound assumes that every link not yet recomputed becomes flat.
2. A swap leaves the network connected if both removed links still have a detour of at most three steps.
   Only otherwise is the whole network searched.
3. A proposed new link is located by counting and not by listing all pairs.
"""
from pathlib import Path
import sys

from numba import njit
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/"experiments/EXP-048"))
from run_exp048 import (_exact_orc_edge_lazy_ultra as curvature, _is_connected_fast as connected, _list_non_bridges_fast as non_bridges,
                        _rng_next, _rng_u01, _toggle_fast as toggle)


@njit(cache=False)
def _detour(A, A2, adj, deg, u, v):
    """True if a path of two or three steps joins u and v."""
    if A[u, v] != 0 or A2[u, v] > 0:
        return True
    for i in range(deg[u]):
        w = adj[u, i]
        if A2[w, v] > 0:
            return True
    return False


@njit(cache=False)
def _change(A, A2, adj, deg, kmat, near, count, seen, stamp, start, limit, aff_u, aff_v, aff_k):
    """Change of the sum of squared curvatures over touched links, or a flag once it must exceed the limit."""
    n_aff, rest = 0, 0.
    for idx in range(count):
        a = near[idx]
        for j in range(deg[a]):
            b = adj[a, j]
            x, y = (a, b) if a < b else (b, a)
            if seen[x, y] != stamp:
                seen[x, y] = stamp
                aff_u[n_aff], aff_v[n_aff] = x, y
                rest += kmat[x, y]*kmat[x, y]
                n_aff += 1
    total = start
    if total-rest > limit:
        return total, n_aff, False
    for i in range(n_aff):
        x, y = aff_u[i], aff_v[i]
        old, new = kmat[x, y], curvature(A, A2, adj, deg, x, y)
        total += new*new-old*old
        rest -= old*old
        aff_k[i] = new
        if new != 0. and total-rest > limit:
            return total, n_aff, False
    return total, n_aff, True


@njit(cache=False)
def _write(kmat, aff_u, aff_v, aff_k, n_aff):
    for i in range(n_aff):
        kmat[aff_u[i], aff_v[i]] = kmat[aff_v[i], aff_u[i]] = aff_k[i]


@njit(cache=False)
def _around(adj, deg, ends, near, mark, stamp, pairwise):
    """The given dots and their neighbors, each once. The order fixes how rounding errors add up, so it copies the original."""
    count = 0
    if pairwise:
        for e in ends:
            mark[e] = stamp
            near[count] = e
            count += 1
    for e in ends:
        if mark[e] != stamp:
            mark[e] = stamp
            near[count] = e
            count += 1
        for k in range(deg[e]):
            w = adj[e, k]
            if mark[w] != stamp:
                mark[w] = stamp
                near[count] = w
                count += 1
    return count


@njit(cache=False)
def _proper4(sign, adj, deg):
    for i in range(len(sign)):
        if deg[i] != 4:
            return False
        for j in range(4):
            if sign[i] == sign[adj[i, j]]:
                return False
    return True


@njit(inline="always")
def _include(u, v, seen, stamp, left, right, count):
    a, b = min(u, v), max(u, v)
    if seen[a, b] != stamp:
        seen[a, b] = stamp
        left[count], right[count] = a, b
        count += 1
    return count


@njit(inline="always")
def _square_sides(A, adj, u, v, seen, stamp, left, right, count):
    """Other sides of every square through uv."""
    for j in range(4):
        x = adj[u, j]
        if x != v:
            for h in range(4):
                y = adj[v, h]
                if y != u and A[x, y]:
                    count = _include(u, x, seen, stamp, left, right, count)
                    count = _include(x, y, seen, stamp, left, right, count)
                    count = _include(y, v, seen, stamp, left, right, count)
    return count


@njit(cache=False)
def _change4(A, A2, adj, deg, kmat, count, start, limit, left, right, new_k):
    # In a proper four-regular graph the cost between the two neighbor
    # triples is 1 on a square and 3 otherwise. Only an edge gaining or
    # losing a square can change its maximum matching, hence curvature.
    # The terms are multiples of 1/16, so their order does not affect MH.
    total = start
    for i in range(count):
        total -= kmat[left[i], right[i]]**2
    for i in range(count):
        if total > limit:
            return total, count, False
        a, b = left[i], right[i]
        k = curvature(A, A2, adj, deg, a, b)
        total += k*k
        new_k[i] = k
    return total, count, True


@njit(cache=False)
def _boundary(adj, deg, kmat, k2, watch, step):
    """Interrupt on a possible sheet or on disorder. The caller checks the full surface predicate."""
    if watch is None:
        return False
    if abs(k2) > 1e-8:
        if watch[0] <= 0:
            return False
        bent = 0
        for u in range(len(deg)):
            for j in range(deg[u]):
                v = adj[u, j]
                if u < v and abs(kmat[u, v]) > 1e-9:
                    bent += 1
        if bent < watch[0]:
            return False
    watch[1] = step
    return True


@njit(cache=False)
def run(S, A, A2, adj, deg, kmat, sum_k2, sum_cong, J, gamma, lam, eta, T, n_steps, p_add_del, p_local, seed, watch=None, sparse=False):
    """Returns the same tuple as the original stage. S has shape (1, n) and is only read."""
    n, inv_T, state, stamp = A.shape[0], 1./T, seed, 0
    sign = S[0]
    proper = sparse and _proper4(sign, adj, deg)
    mark, near = np.zeros(n, np.int32), np.empty(n, np.int32)
    seen = np.zeros((n, n), np.int32)
    aff_u, aff_v, aff_k = np.empty(n*n, np.int32), np.empty(n*n, np.int32), np.empty(n*n)
    proposed = accepted = links = 0
    for i in range(n):
        links += deg[i]
    links //= 2
    slack = 1e-9
    for step_index in range(n_steps):
        state, move = _rng_u01(state)
        if move < p_add_del:
            a_cnt = n*(n-1)//2-links
            nb_u, nb_v, b_cur = non_bridges(adj, deg)
            if b_cur == 0:
                p_add, add = 1., True
            elif a_cnt == 0:
                p_add, add = 0., False
            else:
                p_add = .5
                state, r = _rng_u01(state)
                add = r < .5
            proposed += 1
            stamp += 1
            state, rp = _rng_next(state)
            if add:
                left, u = int(np.int64(rp % np.uint64(a_cnt))), 0
                while True:
                    free = n-1-u
                    for k in range(deg[u]):
                        free -= adj[u, k] > u
                    if left < free:
                        break
                    left -= free
                    u += 1
                v = u
                while True:
                    v += 1
                    if A[u, v] == 0:
                        if left == 0:
                            break
                        left -= 1
                step = 1
            else:
                pick = int(np.int64(rp % np.uint64(b_cur)))
                u, v, step = nb_u[pick], nb_v[pick], -1
            count = _around(adj, deg, (u, v), near, mark, stamp, True)
            du, dv = deg[u], deg[v]
            spin = -step*J*float(sign[u]*sign[v])
            degree = lam*float((du+step-4)**2-(du-4)**2+(dv+step-4)**2-(dv-4)**2)
            d_cong = toggle(A, A2, adj, deg, u, v, step)
            fixed = spin+degree+eta*float(d_cong)
            after, peek = _rng_u01(state)
            # The Hastings factor is at most twice the number of free pairs or links.
            most = np.log(2.*max(a_cnt, b_cur))
            limit = (T*(most-np.log(max(peek, 1e-300)))-fixed)/gamma+slack
            limit = max(limit, (T*most-fixed)/gamma+slack)
            start = 0. if add else -kmat[u, v]**2
            d_k2, n_aff, full = _change(A, A2, adj, deg, kmat, near, count, seen, stamp, start, limit, aff_u, aff_v, aff_k)
            accept = False
            if full:
                _, _, b_new = non_bridges(adj, deg)
                if add:
                    ratio = ((1. if a_cnt == 1 else .5)*float(a_cnt))/(p_add*float(b_new))
                else:
                    ratio = ((1. if b_new == 0 else .5)*float(b_cur))/((1.-p_add)*float(a_cnt+1))
                # Same order of addition as the original, so that rounding agrees too.
                log_acc = np.log(ratio)-(spin+gamma*d_k2+degree+eta*float(d_cong))*inv_T
                accept = log_acc >= 0.
                if not accept:
                    state = after
                    accept = peek < np.exp(log_acc)
            else:
                state = after
            if accept:
                sum_cong += d_cong
                sum_k2 += d_k2
                links += step
                if not add:
                    kmat[u, v] = kmat[v, u] = 0.
                _write(kmat, aff_u, aff_v, aff_k, n_aff)
                accepted += 1
                proper = sparse and _proper4(sign, adj, deg)
                if _boundary(adj, deg, kmat, sum_k2, watch, step_index+1):
                    break
            else:
                toggle(A, A2, adj, deg, u, v, -step)
            continue
        if move < p_add_del+p_local:
            state, r = _rng_next(state)
            z = int(np.int64(r % np.uint64(n)))
            dz = deg[z]
            if dz < 2:
                continue
            state, r = _rng_next(state)
            ia = int(np.int64(r % np.uint64(dz)))
            state, r = _rng_next(state)
            ib = int(np.int64(r % np.uint64(dz-1)))
            if ib >= ia:
                ib += 1
            a, b = adj[z, ia], adj[z, ib]
            da, db = deg[a], deg[b]
            if da < 2 or db < 2:
                continue
            state, r = _rng_next(state)
            c = adj[a, int(np.int64(r % np.uint64(da-1)))]
            if c == z:
                c = adj[a, da-1]
            state, r = _rng_next(state)
            d = adj[b, int(np.int64(r % np.uint64(db-1)))]
            if d == z:
                d = adj[b, db-1]
            if c == b or d == a or c == d or A[a, d] != 0 or A[b, c] != 0:
                continue
            u, v, x, y = a, c, d, b
        else:
            if links < 2:
                continue
            state, r = _rng_next(state)
            first = int(np.int64(r % np.uint64(links)))
            state, r = _rng_next(state)
            second = int(np.int64(r % np.uint64(links-1)))
            if second >= first:
                second += 1
            u = v = x = y = -1
            m = 0
            for i in range(n):
                for k in range(deg[i]):
                    j = adj[i, k]
                    if i < j:
                        if m == first:
                            u, v = i, j
                        if m == second:
                            x, y = i, j
                        m += 1
                if u >= 0 and x >= 0:
                    break
            state, r = _rng_next(state)
            if (r & np.uint64(1)) != np.uint64(0):
                x, y = y, x
            if u == x or u == y or v == x or v == y or A[u, x] != 0 or A[v, y] != 0:
                continue
        proposed += 1
        stamp += 1
        local4 = proper and sign[u] != sign[x]
        if local4:
            # Neither changed pair can lie together in a square. The two
            # possible cross links are either absent or join equal signs.
            count = _include(u, x, seen, stamp, aff_u, aff_v, 0)
            count = _include(v, y, seen, stamp, aff_u, aff_v, count)
            count = _square_sides(A, adj, u, v, seen, stamp, aff_u, aff_v, count)
            count = _square_sides(A, adj, x, y, seen, stamp, aff_u, aff_v, count)
        else:
            count = _around(adj, deg, (u, v, x, y), near, mark, stamp, False)
        d_cong = toggle(A, A2, adj, deg, u, v, -1)
        d_cong += toggle(A, A2, adj, deg, x, y, -1)
        d_cong += toggle(A, A2, adj, deg, u, x, 1)
        d_cong += toggle(A, A2, adj, deg, v, y, 1)
        accept = False
        if (_detour(A, A2, adj, deg, u, v) and _detour(A, A2, adj, deg, x, y)) or connected(adj, deg):
            spin = -J*float(sign[u]*sign[x]+sign[v]*sign[y]-sign[u]*sign[v]-sign[x]*sign[y])
            fixed = spin+eta*float(d_cong)
            after, peek = _rng_u01(state)
            limit = (-T*np.log(max(peek, 1e-300))-fixed)/gamma+slack
            start = -kmat[u, v]**2-kmat[x, y]**2
            if local4:
                count = _square_sides(A, adj, u, x, seen, stamp, aff_u, aff_v, count)
                count = _square_sides(A, adj, v, y, seen, stamp, aff_u, aff_v, count)
                d_k2, n_aff, full = _change4(A, A2, adj, deg, kmat, count, start, limit, aff_u, aff_v, aff_k)
            else:
                d_k2, n_aff, full = _change(A, A2, adj, deg, kmat, near, count, seen, stamp, start, limit, aff_u, aff_v, aff_k)
            if full:
                dH = spin+gamma*d_k2+eta*float(d_cong)
                accept = dH <= 0.
                if not accept:
                    state = after
                    accept = peek < np.exp(-dH*inv_T)
            else:
                state = after
        if accept:
            sum_cong += d_cong
            sum_k2 += d_k2
            kmat[u, v] = kmat[v, u] = kmat[x, y] = kmat[y, x] = 0.
            _write(kmat, aff_u, aff_v, aff_k, n_aff)
            accepted += 1
            proper = local4 or (sparse and _proper4(sign, adj, deg))
            if _boundary(adj, deg, kmat, sum_k2, watch, step_index+1):
                break
        else:
            toggle(A, A2, adj, deg, v, y, -1)
            toggle(A, A2, adj, deg, u, x, -1)
            toggle(A, A2, adj, deg, x, y, 1)
            toggle(A, A2, adj, deg, u, v, 1)
    return sum_k2, sum_cong, proposed, accepted, state
