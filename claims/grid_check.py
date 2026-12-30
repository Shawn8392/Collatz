# Compare claim-1 gridLo pairs (N, B) (copied from the fetched page) with M(N) from the residue method.
import sys, time
sys.path.insert(0, "/tmp/cc_scripts")
from tworise import residue
pairs = [(72, 84), (73, 84), (74, 84), (75, 84), (76, 84), (114, 120), (115, 120), (116, 120), (117, 124),
         (118, 124), (119, 124), (120, 125), (121, 127), (122, 128), (123, 128), (187, 194), (188, 196), (189, 196),
         (190, 196), (191, 196), (193, 197), (194, 199), (195, 200), (196, 206), (301, 308),
         (483, 491), (487, 495), (501, 512), (775, 782), (799, 805)]
for N, B in pairs:
    t = time.time()
    M, arg = residue(N)
    flag = "OK (tight)" if M == B else ("OK (slack %d)" % (B - M) if M < B else "VIOLATION")
    print(N, "B =", B, "M(N) =", M, flag, "arg", arg, "%.1fs" % (time.time() - t), flush=True)
