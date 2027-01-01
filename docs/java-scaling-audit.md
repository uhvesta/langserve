# Java Scaling & Algorithmic Complexity Audit (3E.3)

Audit of the five pathological input shapes flagged in REDEYE §3E.3 against `langserve` Java semantic analysis (`6bcdb06d`), with scoped behavior-preserving fixes applied on branch `fix/3e3-ls-scaling` and remediation plans for items that require `JPool`/`Line`/`JAttr` restructuring or coordinate with sibling perf branches (`fix/3e1-repeat-ls`, `fix/3e2-perf-ls`, `fix/3e1-pf-repeat-safe`).

## Summary Matrix (Ranked by Asymptotic Severity)

| Rank | Shape | Location | Before | After / Status | Notes |
| --- | --- | --- | --- | --- | --- |
| 1 | Diamond interfaces | `engine/sem/java_infer.blood` `Q.ja_depth` | `O(2^N)` (capped at depth 60) | **Fixed:** `O(V + E)` | Memoized DFS (`Q.ja_depth_memo`) with cycle state and exact `depth + h > 60` equivalence |
| 2 | Deep conditionals | `engine/sem/java_infer.blood` `Q.ja_number_cond` / `Q.ja_put_into` | `O(D^2)` walking up enclosing conditionals (amplified with unmemoized `ja_sort`) | **Fixed:** `O(D)` in `ja_put_into` | Local `cond_memo: Map<u32, u8>` shared across `while up != NONE` loop; no `JAttr`/`JInferred` struct changes |
| 3 | Deep conditionals | `engine/sem/java_attr.blood` `Q.ja_sort`, `Q.ja_wanted`, `Q.ja_alone` | `O(2^D)` / `O(D^2)` | **Partial / Documented** | `fix/3e2-perf-ls` adds `JAttr.sorts` memo (only when `lam_given`/`solving`/`asked` are empty). `fix/3e1-pf-repeat-safe` memoizes `Q.jattr_ty`. Remaining gaps documented below |
| 4 | Diamond interfaces | `engine/sem/java.blood` `Q.java_chain` | `O(K^3)` round-by-round double loop | **Fixed:** `O(V + E)` | Layered Kahn peeling over direct superinterfaces (`kin_r[0..direct]`), preserving exact cycle behavior |
| 5 | Diamond interfaces | `engine/sem/java.blood` `Q.java_lub_least` | `O(K^3)` cold / `O(K^2)` warm + `sub_memo` pollution | **Fixed:** `O((|us|+|vs|+|shared|) * K)` | `Set<Ref>` for `v_ups`, `seen_shared`, and `dominated`; unused `Q.java_any_sub` removed |
| 6 | Nested generic calls | `engine/sem/java_infer.blood` `JInf.reach` / `Q.inf_resolve` | `O(V^2)` per `reach`, `O(V^3)` per resolve step (`O(V^4)` worst case) | **Fixed:** `O(V + E)` per `reach` | `Vec<bool>` visited array, reused `named` buffer, skip `j == i` and singleton `set.len() == 1` |
| 7 | Many overloads | `engine/sem/java_over.blood` `Q.java_choose_in` / `Q.java_choose_j_in` | `O(N^2)` pairwise `java_nearer` / `java_nearer_j` winner loop, `O(N^2 * A)` `java_exact` / `java_exact_j`, `O(N^2 * A)` `can_ambig` `whole` check | **Fixed:** `O(N)` tournament + verify (`<= 2N - 2` calls) with non-strict fallback; `O(N * A)` exact precompute & `whole` check | `ty_erased_has_var` / `jty_erased_has_var` handle non-transitive `TY_VAR` bounds; `java_nearer_info` / `java_nearer_j_info` flag non-strict same-raw/SAM/`java_sub_mixed` edges |
| 8 | Nested generic calls | `engine/sem/java_infer.blood` `Q.ja_lows` / `Q.ja_lows_of` | `O(B^8)` worst case (depth-capped at 8) | **Documented** | Unmemoized tree walk; also bounded by `busy.len() > 8` in `ja_infer` and `INF_STEPS = 6000` |
| 9 | Long inheritance chains | `engine/sem/java.blood` `Q.java_line` | `O(N^2)` time & memory copying flat `kin` across every hop (capped at 400) | **Early `break` fixed; core documented** | Changed `continue` to `break` when `o.kin.len() > 400`. Eliminating `O(N^2)` requires restructuring `Line` / `JPool` |
| 10 | Many overloads | `engine/sem/java_over.blood` `Q.java_merge` / `Q.java_merge_j` | `O(N^2)` for same-class overloads / diamond inherited overloads | **Documented** | `fix/3e2-perf-ls` already avoids same-class scanning in `java_merge_j` for `pmax != 0` via `before` |
| 11 | Many overloads | `engine/sem/java_over.blood` `can_ambig` `maximal` computation | `O(N^2)` double loop calling `java_nearer` twice per pair | **Documented** | Only reached when no single winner exists and all args/params are concrete/known |
| 12 | Diamond / chain | `engine/sem/java.blood` `Q.java_member_in`, `Q.java_as`, `Q.java_is_sub`, `Q.java_bounds` | `java_bounds`: `O(1)` memoized; `java_is_sub`: `O(1)` memoized / `O(K)` cold; `java_as`: `O(K)` unmemoized; `java_member_in` ambig check: `O(K^2)` when member exists in many supertypes | **Documented** | See `JPool` / `Line` remediation below |

---

## Detailed Findings & Remediation for Deferred Items

### 1. Nested Generic Calls (`f(f(f(...(x)...)))`)

- **`Q.ja_lows` / `Q.ja_lows_of`** (`engine/sem/java_infer.blood`):
  - Bounded by `depth > 8` (`ja_lows`) / `depth >= 8` (`ja_lows_of`). With multi-argument generic calls referencing `T` in multiple parameter positions, worst-case branching is `B^8` before cutting off.
  - **Remediation**: Add a per-query `(node_id, g_ptr)` memo table on `JInferred` (or pass a local `Map<u64, ...>` from `ja_sort_alone`) once `ja_infer` branches settle.
- **`Q.ja_infer` hard limits** (`engine/sem/java_infer.blood`):
  - `JInf.vars.len()` capped at 250 (`ptr: u8`), `inf_call` stops at `vars.len() > 120`, `busy.len() > 8`, `INF_STEPS = 6000`.
  - When `a.inf.busy.len() > 0`, `a.inf.at.insert(id, r)` is skipped, so nested calls re-walk `ja_root` up the AST.
  - **Remediation**: Consider storing `at` in a temporary stack-scoped map during active inference or widening `IVar` indexing beyond `u8` if real code exceeds 120 vars.
- **`Q.inf_resolve` SCC search**:
  - `JInf.reach` is now `O(V + E)` and skips singleton `set.len() == 1` and `j == i`. Remaining worst case for a single large coupled SCC of size `V` is `O(V * (V + E))` per resolve iteration.
  - **Remediation**: Replace repeated `reach(j)` calls with Tarjan's SCC algorithm in `O(V + E)` picking the smallest sink SCC (matching BFS tie-breaking order if needed).
- **`Q.inf_set`** (`engine/sem/java_infer.blood`):
  - Scans all `s.vars` on every variable instantiation (`O(V)` per resolved var, `O(V^2)` total). Bounded by `vars.len() <= 250`; an inverted dependency list `waiters[i]` would reduce this if `V` limit is ever raised.
- **`Q.ja_ground_typed`** (`engine/sem/java_infer.blood`):
  - Recurses over intersection type components `to.args` and calls `q.jattr_ty` on explicit lambda parameter type annotations once per component.
  - **Remediation**: Hoist `written` computation before iterating `to.args` when `to.is_b("&")`.

### 2. Diamond Interfaces (`I0 -> I1a, I1b -> ...`)

- **`Q.java_line`** (`engine/sem/java.blood`):
  - Already deduplicates via `seen: Set<Ref>` and caps `o.kin` at 400 (now uses `break` instead of `continue` once capped).
  - Note: For a hierarchy with >400 distinct ancestors, `o.kin` silently drops ancestors past 400, which can affect `java_is_sub`, `java_as`, `java_lub_least`, and `java_chain` on extreme graphs.
- **`Q.java_as`** (`engine/sem/java.blood`):
  - Performs a linear scan over `q.line(id).kin_r` (up to ~402 entries) with no memoization.
  - **Remediation (requires `Line` / `JPool` change)**: Add a `kin_idx: Map<Ref, u32>` on `Line` (or build lazily when `kin_r.len() > 16`) to make both `java_as` and cold `java_is_sub` `O(1)`.
- **`Q.java_lub_obj_d`** (`engine/sem/java.blood`):
  - Calls `q.java_same(a.args[i], b.args[i])` twice per type argument (in the `any_diff` pre-pass and the build loop) and recurses with depth cap 6 (branching factor = arity of generic type).
  - **Remediation**: Cache per-arg `same` results in the first loop or memoize `java_lub_obj_d` in `JPool` if profiling shows deep generic LUBs.

### 3. Deep Conditionals (`c ? (c ? ... : ...) : ...`)

- **`Q.ja_sort`** (`engine/sem/java_attr.blood`):
  - `fix/3e2-perf-ls` memoizes `ja_sort` in `JAttr.sorts` keyed by `(id << 1) | below` **only when** `q.lam_given.len() == 0 && a.solving.len() == 0 && a.asked.len() == 0`.
  - Deep conditionals inside method call arguments or lambdas bypass that memo and remain unmemoized on nested `ja_wanted` -> `ja_sort` walks.
  - **Remediation (after `fix/3e2-perf-ls` lands)**: Allow local per-query `sorts` memoization even while `a.solving.len() > 0` when the result does not depend on any active `solving`/`asked` node (or key/snapshot by stack depth).
- **`Q.ja_wanted`** (`engine/sem/java_attr.blood`):
  - Walks up enclosing `J_COND` nodes calling `q.ja_sort(cx, mut a, pi)` at every level with no memoization of `ja_wanted` itself.
  - **Remediation (requires `JAttr` field)**: Memoize `ja_wanted` on `JAttr` when `a.quiet(q)` (similar to `JAttr.sorts` / `JAttr.solved`) or pass a local `sorts` memo during upward walks.
- **`Q.ja_alone`** (`engine/sem/java_attr.blood`):
  - Calls `q.jattr_ty` on every arm; addressed for quiet contexts by `fix/3e1-pf-repeat-safe`'s `Q.jattr_ty` memo.
- **`Q.java_cond` / `ja_number_cond`**:
  - `Q.ja_put_into` now shares a local `cond_memo: Map<u32, u8>` across its upward `while` loop, eliminating `O(D^2)` re-traversal of `ja_number_cond` within a single `ja_put_into` call.
  - Note: `ja_number_cond` still invokes `ja_sort(b)` for non-`J_COND` arms (e.g. a `J_SWITCH` containing nested `J_COND`s).

### 4. Long Inheritance Chains (`C0 -> C1 -> ... -> CN`)

- **`Q.java_line`** (`engine/sem/java.blood`):
  - Stores a flattened `kin: Vec<Kin>` + `kin_r: Vec<Ref>` + `kin_f: Vec<u8>` on every `Line`, copying all ancestors from each direct base across every hop: **`O(N^2)` time and memory** for a chain of length `N` (capped at 400).
  - **Remediation (requires `Line` / `JPool` restructuring)**:
    1. Keep only direct edges + lazy flattened/indexed cache for hot classes, or
    2. Use persistent/shared ancestor slices (`kin_pool: Vec<Kin>` with parent-chain links for single inheritance), or
    3. Use `HashMap`/sorted-`Ref` index when `kin_r.len() > 16`.
    - Also skip `java_subst` when `b.args.len() == 0 && !raw` (avoiding per-hop `Ty` tree cloning for non-generic classes; verify no malformed stray `TY_VAR` references `b.r`).
- **`Q.java_bounds`** (`engine/sem/java.blood`):
  - Already memoized in `q.jt.bounds_memo` (`O(1)` warm lookup). Bound-chain walks in `java_bound_open` (14 steps) and `java_upper_in` (depth 8) are bounded.
- **`Q.java_member_in`** (`engine/sem/java.blood`):
  - Linear scan over `kin_r` gated by `java_line_has` Bloom filter (`O(K)`). The secondary ambiguity loops (lines 1213-1224 and 1234-1248) are `O(K^2)` in the worst case when many supertypes declare a member with the same name hash `h`.
  - **Remediation**: Pre-check whether `p1_own` is a class vs interface and stop once an incompatible member is found (already breaks on first `hit.ambig = true`); if needed, track minimal owning types in a `Vec<Ref>` during a single pass.

### 5. Many Overloads (`m(T1)`, `m(T2)`, ..., `m(TN)`)

- **`Q.java_choose_in` / `Q.java_choose_j_in`** (`engine/sem/java_over.blood`):
  - Now use:
    1. `O(N * arity)` precomputation of `all_same_len` and 3-state `same_erased_state` before checking `java_exact` / `java_exact_j`.
    2. Single-pass tournament + verification pass (`<= 2N - 2` calls to `java_nearer` / `java_nearer_j`) with `saw_non_strict` fallback only when non-strict edges occur (same raw class with different type args, SAM lambda return comparison, or `java_sub_mixed`).
    3. `O(N * arity)` `can_ambig` `whole` check via `first_r` / `two_distinct` / `any_incomplete`.
  - **Remaining quadratic paths**:
    - `can_ambig` `maximal` computation (`for i in fit { for j in fit { java_nearer(j, i) && !java_nearer(i, j) } }`) — only runs when no unique winner exists and all candidate/argument types are concrete and known.
    - `can_ambig` `same_params` loop across maximal candidates from distinct parent classes — could be hashed by erased signature tuple in `O(N * arity)`.
- **`Q.java_merge` / `Q.java_merge_j`** (`engine/sem/java_over.blood`):
  - `fix/3e2-perf-ls` optimizes `java_merge_j` with a `before` index to skip same-class overloads when `y.pmax != 0`.
  - `java_merge` (non-`j` path) still scans `0..out.len()`; mirroring `before` after `fix/3e2-perf-ls` lands avoids merge conflicts.
- **`Q.java_settled` / `Q.java_only_left`** (`engine/sem/java_over.blood`):
  - Both are already `O(N * arity)` (called at most once on the chosen winner or sole remaining candidate).
- **`Q.java_named` / `Q.java_only_of`** (`engine/sem/java_infer.blood`):
  - `java_named` scans `x.sym + 1 .. syms.len()` per ancestor (`O(K * S)`) instead of using `by_name` (`name_range`), and `java_only_of` is `O(N^2)` over matched candidates.
  - **Remediation**: Switch `java_named` to `q.w.x.name_range(x.file, h)` and apply the same tournament pattern to `java_only_of` if profiled hot.
