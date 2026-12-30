#!/usr/bin/env python3
"""Runs verify_cycles3.main() unchanged, except that chain() is memoized on its arguments (X0, m).

Same arguments and output as verify_cycles3.py (usage: python3 verify_cycles3_memo.py m_max [m_min] [--extra] [--m3]).
Why the output is identical: chain(X0, m) is a pure function of (X0, m) and of the tables, which main() loads
before the first call and never changes afterwards; its result is returned here as a tuple, and rule_out(),
target() and tail_sum() only read it (sum, indexing).  Many candidates share X0 (X0 is log2 of an integer
rounded to 2^-10), so most chain() calls become cache hits.  Nothing else is changed."""
import functools
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import verify_cycles3 as v          # noqa: E402

_chain = v.chain


@functools.lru_cache(maxsize=1 << 18)
def chain(X0, m):
    return tuple(_chain(X0, m))


v.chain = chain

if __name__ == "__main__":
    ok = v.main()
    print(f"(memoized chain(): {chain.cache_info()})")
    sys.exit(0 if ok else 1)
