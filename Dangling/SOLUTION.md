# Dangling — Solution

## Flag
TUCTF{y0u_f0und_th3_d4ngl1ng_c0mm1t}

## Method
The vending-machine repo (snackbot) had its refs and reflog cleaned, but three commits
remained as dangling (unreachable) objects in .git/objects.

1. `git fsck --unreachable` in the repo surfaced three dangling commits:
   - `80fe9e7` — commit message: "oops left the real flag in here" → contains the real flag
   - `84f16a0` — old decoy flag (`flag{r0t4t3d_2019...}`)
   - `36d61bc` — decoy commit with fake AWS credentials
2. Read the dangling commit with `git show 80fe9e7` (or `git cat-file -p`) to recover the flag.

The real flag is the `TUCTF{...}` value; the other two commits are deliberate decoys.
