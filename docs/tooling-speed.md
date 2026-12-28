# Faster loops with many worktrees

Three tools, for several agents working at once on one Mac. All run Blood through `tools/b.py`; the agents' copies are
`b`, `warm.py` (and `seed`) and `reaching.py` in the session scratchpad.

## Run only the tests a change reaches

    tools/reaching.py            # everything changed since the branch left work/landed
    tools/reaching.py HEAD       # only what is not committed yet
    tools/reaching.py --dry-run  # say what it would run

It is `blood test <changed files> --all-reaching` (the run says `scope=reaching`). It falls back to every engine test when
a file was removed or renamed, a manifest changed, or a source folder holds a changed file that is not Blood source.

Use it in the edit loop. `-k` is still quickest for one bug. Before handing in, `blood test engine`: the gate does too.
A full run already executes only tests whose code changed (results are kept); the selection by file saves the work of
looking at all the others.

## New worktrees start warm

`tools/warm.py wt NAME` makes `../langserve-NAME` with a copy-on-write clone of what the compiler worked out for
work/landed. A worktree made in another way gets the same from `b` before its first check, build or test.

The kept store is one per compiler binary (`~/.cache/langserve-gold/<digest>`). The merge gate refreshes it
(`warm.py seed --save`) after it passed. When a new compiler is installed, the first `b` run starts `warm.py refresh` in
the background (lowest priority; log in `~/.cache/langserve-gold/refresh.log`), and worktrees whose results predate the
compiler get the new kept store on their next run.

## The queue

See the head of `tools/b.py`. What the log of 27-28 December showed, 1,487 runs: 28 h spent waiting for 27.5 h of
running. A run of the compiler uses 1.1 to 1.5 of the 10 cores; what limits how many go at once is memory (16 GB;
2 to 3.4 GB a run, up to 7 GB, a compiler self-build 9 GB). `b` keeps three costly places and one for work of
seconds, starts no build or test while less than 20% of memory is free, and runs one compiler self-build at a time. 281 runs were asked for while their worktree
already had one going, and the place kept for optimised builds stood idle while dev work waited.
