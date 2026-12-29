# Speed of a first Rust check

Target: a first `check` costs at most 2.5 times what `status` (read, lex, parse, index) costs, and the
giant aws-emulator (32.6M lines, 91,456 files, 474 crates) is done in 10 s on 8+2 cores. Measured with
`hot.py` in cycles and with retired instructions, since wall time follows the machine's load.

## Where it stands
In G instructions, `work/rust-src` at 0a46911 before and b4a228be now; the output is the same but for false
errors mended.

| | parse | check before | check now | x parse now |
|---|---|---|---|---|
| tokio | 1.0 | 34.0 | 27.9 | 28 |
| diesel | 1.6 | 73.3 | 66.8 | 42 |
| ruff | 5.6 | 213.7 | 94.1 | 17 |

In cycles the factors are lower, since checking has more instructions per cycle than reading files: 21, 29
and 15 when last measured with `hot.py`.

Growth, in CPU seconds for sets of crates of aws-emulator (n1, n2: after causes 1, and 1 to 3):

| lines | before | s per M lines | now | s per M lines |
|---|---|---|---|---|
| 0.52M | 8.5 | 16 | 6.5 | 13 |
| 2.30M | 49 | 21 | 26 | 11 |
| 7.39M | 248 | 34 | 85 | 11 |

There was no hang: cost had a part that grew with the square of the size. Up to 7.4M lines it is a line now.

The whole of aws-emulator, 139,020 files with what it leads to, by the causes 6 to 10 below. The output, 138
errors, is the same in each row. Wall time follows the load of the machine, which others used as well; the
instructions do not.

| after | G instructions | G cycles | CPU s | wall s | load | memory |
|---|---|---|---|---|---|---|
| (before) | 7338 | 3738 | 1289 | 561 | 33 to 124 | 1.96 GiB |
| 6, 7 | 4161 | 2187 | 766 | 256 | 26 to 37 | 2.56 GiB |
| 8 | 3773 | 1803 | 625 | 245 | 42 to 59 | 2.56 GiB |
| 9 | 2494 | 1148 | 396 | 147 | 45 to 49 | 2.55 GiB |
| 10 | 2160 | 1155 | 409 | 201 | 37 to 42 | 2.18 GiB |

Without a profiler, on a machine with a load of about 20, and with the rules of 2427b043 (96 errors) in both:

| | G instructions | G cycles | CPU s | wall s | memory |
|---|---|---|---|---|---|
| without 6 to 10 and what came after | 7754 | 3451 | 1195 | 188 | 4.66 GiB |
| with | 2152 | 1022 | 355 | 88 | 2.63 GiB |

The profiler ran for 150 s of the last row of the first table and only for some seconds of the others, so its CPU and wall time
are too high. That is 11 CPU s per million lines, as in the smaller sets: nothing is known to grow any more.
The main thread is in the parallel check for 88% of the time, in loading and the survey after it for 8%.

## What was wrong
1. `Type::new` went through every function called `new` anywhere (`Index.chain`, 28% of the time at 7.4M
   lines). The index has rows by name and head name of the impl.
2. Each worker asked for the parent module of every file.
3. Whether a macro could write an impl for a type went through the words of all files, per type.
4. Files that wait for something that is not there were asked again for forty rounds.
5. Every batch of every round started with empty memos. They go from batch to batch within a round. Over a
   load only what the embedded library's own declarations say is kept: a first version kept every answer
   that lacked nothing, and serde then had false errors in some runs, since a name can lead elsewhere once
   more files are there.

6. Growth again, seen only in the whole of aws-emulator. Whether a declaration has a twin went through all
   of its name in the repository to use the first 301, and the crate of a file for which something was
   missing was worked out for each of them, by comparing its path with those of 474 manifests: 91 to 96% of
   the first 95 seconds.
7. Every Markdown page compared all names in every directory above it with those of site generators.
8. An associated name was looked for with each of the 5,256 types whose name may be an alias (93 crates:
   42 thousand times), and each call asked for 92 functions of traits whether a crate has their file.
9. One `type Builder = ..` anywhere made the impls of every `Builder` candidates for each call. An impl
   without a trait has to be in the crate of its type.
10. After each load, a file that no usual place declares went through all manifests.

## Idle cores
A check goes in rounds: a sample of the files, what those lack is loaded, they are looked at again, then the
next part. A mid-size repository has 20 to 30 rounds, most with fewer than 40 files, and between them everything
ran on one thread. What was changed:

- A worker takes a thirtieth of the Rust files of a round, not at least 24. A round of 36 files used to be two runs.
- What macro calls among items write is worked out and parsed on all cores (`write_calls`), and only
  put into the index one after the other.
- Build files are read while the sources are parsed.
- `rust_look`, once per load, starts from the last one: only names that the new files declare are gone through again,
  and what files mention is merged in and not sorted anew. A build that worked it out both ways found no difference in
  33 loads (tokio, diesel, rust-analyzer, 31 crates).
- `libc` is a tree of globs under macro calls: one file of tokio went through it in 12 steps. When fewer than 64 files
  wait, the calls of a file that was read are written at once.
- Files that ask for something that was in the index all along (71 stubs in ruff) no longer count as new questions.

Middle of three by turns, at a load of 30 to 80. "Cores" is how many threads wanted to run, by processor time;
the wall is processor time through cores, phase by phase, and for the old program comes out as measured on the
quiet machine (tokio 1.51 s, diesel 2.89, ruff 3.52).

| | cores before | after | wall before | after | CPU s before | after |
|---|---|---|---|---|---|---|
| tokio | 2.3 | 4.1 | 1.66 | 1.03 | 3.8 | 4.1 |
| axum | 1.6 | 4.1 | 1.84 | 1.06 | 2.9 | 4.3 |
| diesel | 2.3 | 5.2 | 3.55 | 2.16 | 8.2 | 10.9 |
| rust-analyzer | 2.9 | 5.4 | 2.96 | 1.93 | 8.6 | 10.8 |
| ruff | 3.6 | 5.7 | 3.82 | 3.04 | 14.1 | 17.4 |

More workers on few files each learn what one learned before: that is the processor time. What is left are chains of
rounds with one or two files each, which wait for one body.

Tried here and dropped: the next part joins as soon as few files are left of the last (diesel 24 rounds -> 14, but
ruff looks at 3,000 files again: 15 -> 23 CPU s); following macro calls after each round (no difference); reading
what the imports of each new library file lead to (rounds as before, more CPU, and one line of ruff changed).

## The budget for 10 s
10 s is about 90 CPU s, or 350 to 400 G instructions: 11k to 12k per line.

| stage | now | budget | how |
|---|---|---|---|
| read, lex, parse, index | 118 G (63 per byte) | 80 G | SIMD for spaces, comments and names |
| everything after | 950 CPU s, measured whole | 270 G | below |

Reading alone takes 4.8 CPU s of the 90, reading and hashing each word 7.4.

What does not help: sharing work between alike generated crates. In 7.4M lines 1.1% are in functions that
occur twice, and 5.1% in functions of the same shape once names and strings are left out.

## What a check is made of
Measured on 28 December in G instructions, which the load of the machine does not change. A build that
checks everything twice in one process shows what one pass costs once every file is there; with
`BLOOD_THREADS=1` nothing is worked out twice by two workers. The output is the same in each.

| | parse | check | with one worker | one loaded pass, one worker |
|---|---|---|---|---|
| tokio | 1.0 | 27.0 | 24.0 | 8.1 |
| diesel | 1.6 | 65.1 | 54.3 | 17.6 |
| 8 crates of aws-emulator | | 42.3 | 36.7 | 20.4 |

The pass itself is 8 to 11 times the parse, and 11 to 17% is what several workers work out each for itself.
The clock on one thread says where the rest goes, in seconds (first visits are the three rounds in which
files are seen for the first time, repeats the 17 to 22 others):

| | first visits | repeats | loading | survey, following names |
|---|---|---|---|---|
| tokio | 1.65 | 0.80 (26%) | 0.44 | 0.21 |
| diesel | 2.01 | 3.03 (44%) | 1.30 | 0.52 |
| rust-analyzer | 3.19 | 1.94 (32%) | 0.55 | 0.41 |

A late round with a single file still costs 10 to 35 ms, since the memos begin anew after each load.

One loaded pass over diesel, by the innermost stage:

| | |
|---|---|
| resolving names (`rs_hit` 15.5%, macros in bodies 10.3%, checks of paths 9.6%, "is it what a macro makes" 4%) | 41% |
| choosing impls | 14% |
| unifying | 12% |
| reading bodies' tokens and trees again | 9% |
| finding methods | 8% |
| lowering declarations | 7% |
| walking the expressions | 6% |
| checks of declarations | 3% |

By machine work: hash maps 13%, allocation and copying 14%, thread-local access 5%. No function has more
than 5%.

## Work per expression
Counted on 28 December in one more pass with every file loaded and one worker. "31 crates" is 2.3M lines of
aws-emulator. A node is one of the syntax tree of a body.

| | diesel | per node | 31 crates | per node |
|---|---|---|---|---|
| nodes | 483k | | 3783k | |
| method lookups | 30k | 0.06 | 322k | 0.09 |
| functions of impls tried for them | 292k | 0.60 | 5098k | 1.35 |
| `Type::f` lookups | 9.9k | 0.02 | 52k | 0.01 |
| candidates seen for them | 514k | 1.06 | 4114k | 1.09 |
| bounds to settle | 82k | 0.17 | 537k | 0.14 |
| "does this type have this trait" asked | 973k | 2.01 | 4003k | 1.06 |
| of these worked out | 344k | 0.71 | 1997k | 0.53 |
| impls tried for them | 552k | 1.14 | 2141k | 0.57 |
| types normalized | 2783k | 5.76 | 12465k | 3.29 |
| types unified | 1951k | 4.04 | 10139k | 2.68 |
| types made | 2924k | 6.05 | 16618k | 4.39 |
| paths resolved, asked | 519k | 1.07 | 1983k | 0.52 |
| paths resolved, worked out | 98k | 0.20 | 364k | 0.10 |

Three counts are out of proportion:

- **Candidates of a name.** A `Type::f` looks at 79 functions (diesel: 52) and a method call tries 16
  (diesel: 10) to find one. In the 31 crates trying them is 13% of the time and `Type::f` 7%.
  Since then functions that take `&A` are passed by for a `&B` before their impl is instantiated: 125.4 ->
  120.3 G in the 31 crates, ruff 84.1 -> 82.4, diesel 55.7 -> 55.3, tokio the same.
- **Questions about traits in diesel**: 973k for 112k methods and bounds, since each impl tried asks for its
  own bounds. Of the questions put to the solver 35% (31 crates: 50%) are not found kept.
- **Paths**, few but dear: one that is worked out costs about 39 thousand instructions.

Allocations were not counted: nothing at hand counts them, and by time they were 14% with copying.

What sharing between workers could give is at most what one worker saves: 143 -> 126 G in the 31 crates, 12%,
for all that is kept and not for names alone. Resuming bodies and keeping more over a load gives nothing in
aws-emulator, where 2,187 of 139,020 files are checked again; it is for repositories such as diesel (44%).

## The redesign
What each part can give at most, as a share of a whole check; estimates from the tables above, nothing of
it is built.

1. **Repeats, 26 to 44%.** Not by loading more before the first body: that was tried (below). A body that
   lacks something should go on from the expression that lacked it, or at least keep the types found before
   it; and memos should be dropped by what a load can change (a name declared in the new files, a glob that
   leads there) and not all at once. The second needs, per answer, the names it looked for: an answer with
   nothing missing may still change, which is how serde got false errors.
2. **Names, up to 25%.** Files, modules and scopes get dense numbers, and the names of each module, with
   what imports and globs bring, one sorted table made after loading and shared read-only. `rs_hit`, the
   check of paths and "is it what a macro makes" become a search in an array. Most of what workers do twice
   goes as well.
3. **Bodies, up to 10%.** Tokens kept from the parse in place of lexing again; the tree and the types of a
   body in one arena that is reset and not freed.
4. **Impls, up to 5%.** Heads of impls lowered once and shared.

If each gave all of it, tokio would come from 27 times the parse to about 9, and diesel from 41 to about 10.
**2.5 is not in reach of these four.** What is left then is the inference of every expression, unifying and
choosing impls, about 4 times the parse with nothing wasted; getting below that needs less work per
expression, for which there is no measured plan.

Of these, shared tables (2, 4) and resuming (1) are not built; see the counts above for what is left in them.

Instructions of two runs of one program differ by 1 to 2%, since workers share the files differently each
time. Smaller gains need one worker and several runs.

## Tried, and not worth it
- Following the files that macros write, and those of crates, to their end before the first body. The
  output stays the same; tokio 27.8 G with none of it, 31.2 with what macros in the workspace write, 109
  with everything, 32.8 with macro calls alone. Diesel 66.6, 66.0, 165, 74.9. The rounds stay: what is
  missing comes from types that inference finds, not from imports.
- One round for all files without a sample first: tokio 35.9 G, diesel 85.3, rust-analyzer 89.4 (from 63.7).
- Passing by files made for macro calls that plainly lack a name, without a lookup of their own, and
  hashing the names of primitive types once. It is in, but gives little (one worker, median of three): 1.4% in
  the 31 crates, 1.2% in ruff, nothing that can be told from chance in diesel and tokio.
- A table of the impls of all traits, made once per round and shared: it saved 1 to 3%, cost 0.6% on
  aws-emulator, and as a second way to the same answer gave rust-analyzer 18 false errors.
