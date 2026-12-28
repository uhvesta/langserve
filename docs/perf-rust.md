# Speed of a first Rust check

Target: a first `check` costs at most 2.5 times what `status` (read, lex, parse, index) costs, and the
giant aws-emulator (32.6M lines, 91,456 files, 474 crates) is done in 10 s on 8+2 cores. Measured with
`hot.py` in cycles and with retired instructions, since wall time follows the machine's load.

## Where it stands
In G cycles, base being `work/rust-src` at 0a46911; the output is the same byte for byte.

| | parse | check before | check now | x parse now |
|---|---|---|---|---|
| tokio | 0.5 | 15.9 | 10.3 | 21 |
| diesel | 0.9 | 39.7 | 25.7 | 29 |
| ruff | 3.0 | 146.3 | 45.4 | 15 |

These are of the build before memos kept over a load were cut down to the library's own (see 5).

Growth, in CPU seconds for sets of crates of aws-emulator (n1, n2: after causes 1, and 1 to 3):

| lines | before | s per M lines | now | s per M lines |
|---|---|---|---|---|
| 0.52M | 8.5 | 16 | 6.5 | 13 |
| 2.30M | 49 | 21 | 26 | 11 |
| 7.39M | 248 | 34 | 85 | 11 |

There was no hang: cost had a part that grew with the square of the size, about 3,400 CPU s for all of it
if carried on. Now it is a line, about 75k instructions per line of source. The whole repository has not
been run since; carried on, that is about 2,450 G instructions or 360 CPU s.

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

## The budget for 10 s
10 s is about 90 CPU s, or 350 to 400 G instructions: 11k to 12k per line.

| stage | now | budget | how |
|---|---|---|---|
| read, lex, parse, index | 118 G (63 per byte) | 80 G | SIMD for spaces, comments and names |
| everything after | about 2,300 G | 270 G | below |

Reading alone takes 4.8 CPU s of the 90, reading and hashing each word 7.4.

What does not help: sharing work between alike generated crates. In 7.4M lines 1.1% are in functions that
occur twice, and 5.1% in functions of the same shape once names and strings are left out.

## Steps, by gain
1. Which impls a trait has is worked out by every worker, in every round, for every trait (`rs_impls`, 15%
   of tokio, diesel and ruff with what it calls). To be found once per round for all.
2. Rounds: every load throws away what was worked out. Load what imports, the module tree and macro calls
   lead to before the first body is looked at, so one round does.
3. Lowered declarations of the library, the same in every worker and every run: worked out once and shared
   read-only.
4. Then layout: `RsKey` maps (`std.seek` is the largest single function) by dense numbers per file.

Step 1 to 3 are worth perhaps a factor of two together. The rest of the way to 2.5 is inference itself: it
is 40 to 50% of the time, and no single part of it stands out.
