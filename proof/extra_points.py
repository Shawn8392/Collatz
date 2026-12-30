"""M(N) at a few extra N beyond the grid (for m = 106), by blocker_search.fast_two_rise_max; written to
two_rise_extra.json (kept apart from the grid table used for m <= 105)."""
import json, multiprocessing as mp, os, sys, time
sys.path.insert(0, '/mnt/project-files/collatz')
import blocker_search as bs
OUT = '/mnt/project-files/collatz/two_rise_extra.json'
def job(N):
    t = time.time(); v = bs.fast_two_rise_max(N); return N, v, time.time() - t
if __name__ == '__main__':
    Ns = [int(a) for a in sys.argv[1:]]
    tab = json.load(open(OUT)) if os.path.exists(OUT) else {}
    with mp.Pool(min(len(Ns), 3)) as pool:
        for N, v, dt in pool.imap_unordered(job, Ns):
            tab[str(N)] = v
            json.dump(tab, open(OUT + '.tmp', 'w')); os.replace(OUT + '.tmp', OUT)
            print(f"M({N}) = {v} = N + {v - N} ({dt:.0f} s)", flush=True)
