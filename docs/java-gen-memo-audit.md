# Audit: `java_gen.blood`, `class_facts.blood`, and Java Generation Memo Tables

Base commit: `52167e22` (`fix/ls-2b-batch4-perf`). All line references below are for `52167e22` unless marked fixed.

## Findings (ranked by severity)

### Wrong code / wrong type

1. **[FIXED] `Q.jty_binary` disagrees with `Q.jty_desc` and `Q.jattr_class_name_j` on wildcards, type variables, and intersections**
   - `engine/sem/java_gen.blood:49-53`
   - For `JK_INST` with `n.w == W_SUPER || n.w == W_MIXED`, `Q.jty_binary` returned the bound class binary name instead of `"java/lang/Object"`, contradicting `Q.jty_desc` (`"Ljava/lang/Object;"` via `ja_desc` at `engine/sem/java_attr.blood:2140`) and `Q.jattr_class_name_j` (`engine/sem/java_attr.blood:2061-2063`).
   - For `JK_VAR` and `JK_INTER`, `Q.jty_binary` fell through to `Q.jty_desc(t)` and returned a field descriptor (`"L...;"`) instead of the JVM binary class name (`"..."`).
   - Fix in this commit: return `"java/lang/Object"` for `W_SUPER`/`W_MIXED` `JK_INST` nodes and strip the leading `L` / trailing `;` from `q.jty_desc(t)` in the fallback branch, matching `Q.jattr_class_name_j` (`engine/sem/java_attr.blood:2060-2067`).

2. **Erasure contract split on `W_SUPER` / `W_MIXED` between `java_erased`/`java_erased_j`/`jty_erased` and `jattr_*desc*`**
   - `engine/sem/java.blood:2109-2116, 2126`, `engine/sem/java.blood:2135, 2154-2156`, `engine/sem/java_ty.blood:859`, vs `engine/sem/java_attr.blood:2017, 2061, 2112, 2140`
   - `java_erased`, `java_erased_j`, and `jty_erased` strip `w` on `TY_INST`/`JK_INST` and ignore `w` on `TY_VAR`/`JK_VAR`, returning the raw bound class instead of `java.lang.Object` when `w == W_SUPER || w == W_MIXED`.
   - `pf_intern_wave2_tests.blood:247-248` explicitly locks in `java_erased_j(box_sup) == box_raw` and `java_erased_j(box_mix) == box_raw`, so production code was not changed here. Callers feeding `java_sig_erased` or `java_params_erased` into `jty_desc`/`jty_binary` should be aware that any `W_SUPER`/`W_MIXED` type reaching `java_erased` becomes `w = 0` (the bound class) before `jty_desc` sees it.

3. **`Q.java_params_erased` returns `(0, true)` both for invalid refs and for valid 0-arg methods (and truncated stubs)**
   - `engine/sem/java_gen.blood:74`, `engine/sem/java.blood:2332`
   - `r.file == NONE || r.sym == NONE` returns `(0, true)`, indistinguishable from a 0-arg method (`pf_gen_lead_tests.blood:146-147`).
   - For a non-compact-ctor method whose `y.params.len == 0` but `y.pmax != 0`, `java_params_of` returns `[]` (`engine/sem/java.blood:2332`), so `sure` remains `true` and `(0, true)` can be memoized in `JGenMemo.params`.

4. **`Q.java_open_methods` admits `K_FUNC` while `Q.java_same_override` requires `K_METHOD`**
   - `engine/sem/java_gen.blood:106` vs `engine/sem/relate.blood:47`
   - `!is_callable(z.kind) || z.kind == K_CTOR` admits `K_FUNC` (`6`), `K_METHOD` (`7`). `relate.blood:47` requires `K_METHOD` (`engine/syn/file.blood:16-18, 43`).
   - Latent for parsed Java files because `engine/syn/java.blood` only emits `K_METHOD` and `K_CTOR`, never `K_FUNC`, but looser than `z.kind != K_METHOD`.

5. **Out-of-bounds `JTy` id panics in `Q.jty_desc`, `Q.jty_binary`, and `Q.jattr_desc_j`**
   - `engine/sem/java_gen.blood:40, 51`, `engine/sem/java_attr.blood:2014`
   - Unlike `Q.ja_jdesc` (`engine/sem/java_attr.blood:2100`), these functions index `q.jt.nodes` without checking `t.to_u64() >= q.jt.nodes.len()`.

6. **`Q.java_class` nested-class recursion clobbers `q.argc`**
   - `engine/sem/java.blood:475-476`
   - Sets `q.argc = TYPE_ONLY` without saving/restoring the previous `q.argc`.

### Stale memo / missing invalidation or soundness guards

7. **`Q.java_params_j` and `Q.java_sig_j` omit `tired`, `jt.tired`, `fuel`, and `rung` guards**
   - `engine/sem/java_over.blood:1658-1681`
   - Both lookup and insert into `q.jt.psig_j_memo` and `q.jt.sig_j_memo` check only `q.missed == missed && !q.doubt && !doubt`.
   - Under `q.tired`, `q.jt.tired`, `q.fuel == 0`, or `q.rung()`, a `JT_UNK` result can be cached until `JPool.trim` or `JPool.new()`. `Q.jattr_method_desc` (`engine/sem/java_attr.blood:2150-2182`) calls both helpers; it guards its own `mdesc_memo` properly, so `JT_UNK` fails descriptor generation cleanly rather than poisoning `mdesc_memo`, but `psig_j_memo`/`sig_j_memo` still retain the stale `JT_UNK` entry.

8. **`Q.java_sig`, `Q.java_params_of`, and `Q.java_bounds` have incomplete memo-insert guards**
   - `Q.java_sig` (`engine/sem/java.blood:2278-2279`): sets `q.tired = true` when `q.fuel == 0`, then still inserts into `q.sigs` if `q.missed == missed && !q.doubt`. Also `q.java_text` hitting `q.below(24)` (`engine/sem/java.blood:2454`) returns `Ty {}` without setting `q.doubt` or `q.tired`, allowing `Ty {}` into `q.sigs`. `java_sig_erased` won't cache `JT_UNK` into `gen.rets`, but subsequent calls on the same `Q` see `JT_UNK` until `q.sigs` clears.
   - `Q.java_params_of` (`engine/sem/java.blood:2338, 2374-2378`): inserts into `q.psigs` and `q.jt.psig_meta` checking only `q.missed == missed` (omits `!q.doubt && !q.tired && !q.jt.tired && q.fuel > 0 && !q.rung()`). Also writes `q.at_file = r.file` without restoring `q.at_sym` (safe for `java_type_at` calls passing `cx.owner = r.sym`, though a subtle side effect).
   - `Q.java_bounds` (`engine/sem/java.blood:708`): omits `!q.tired && !q.jt.tired && !q.rung()` and caches `out` even if a bound resolved to `Ty {}`.

9. **`Q.java_class` omits `q.fuel > 0` before inserting into `class_memo`**
   - `engine/sem/java.blood:464`
   - Checks `can_cache && q.missed == missed && !doubt && !q.doubt && !q.tired && !q.jt.tired && !q.rung() && (q.w.jars_known || q.w.closed)` — consistent except for omitting `q.fuel > 0` (positive-only hits `r.file != NONE`, so low risk).

10. **`Q.java_reset` preserves `q.jt` (including `gen`, `bins`, `class_memo`, `desc*_memo`) when `!q.want.is_empty()`**
    - `engine/sem/ty.blood:464, 475-480` vs `Q.inherit` at `engine/sem/ty.blood:407-415`
    - `Q.inherit` drops `old.jt` whenever `!old.want.is_empty() || old.batch_missed`. `Q.java_reset` sets `q.batch_missed = true` and clears `q.want`, `q.missed`, and `q.tired`, but keeps `q.jt` as long as `!q.tired && !q.jt.tired && q.jt.nodes.len() < limit * 12`.
    - Safe for `gen.{descs,params,rets}`, `desc_j_memo`, `erased_j_memo`, `desc_memo`, `mdesc_memo`, and `class_memo` because they guard on `q.missed` / `q.w.jars_known || q.w.closed`, and `w.x` is immutable within a single `check_run` (`engine/api.blood:3291`). Un-guarded maps on `q.jt` (`bins` at `engine/sem/java_attr.blood:2185-2199`, and caller-populated `gen.members` / `gen.above`) stay alive across `java_reset` even when `had_want` was true.

11. **`Q.jattr_binary` caches empty string `""` without `missed`/`doubt`/`tired` guards**
    - `engine/sem/java_attr.blood:2196-2197`
    - If an enclosing class's binary name is temporarily `""`, `q.jt.bins` caches `""` permanently until `JPool.new()`. `q.jt.bins`, `q.jt.fconst`, `q.jt.others`, and `q.jt.annos` are never cleared by `JPool.trim`.

12. **`ClassFacts.has_hidden` does not distinguish `ACC_STATIC` synthetic methods from instance bridges**
    - `engine/idx/jar.blood:765`, `engine/idx/class_facts.blood:154-159`
    - `jar.blood:765` records any method with `m.flags & 0x1002 == 0x1000` (non-private `ACC_SYNTHETIC`, including `ACC_STATIC | ACC_SYNTHETIC` and synthetic `<init>`/`<clinit>`). `has_hidden` matches only `(own, name, desc)` and ignores `flags & 0x0008` (`ACC_STATIC`). Callers checking for an existing synthetic override/bridge must account for static synthetics if a name/descriptor collision is possible.

### Perf / memory / duplication

13. **Three redundant descriptor memo tables on `JPool`**
    - `q.jt.gen.descs` (`engine/sem/java_gen.blood:10, 36, 43`), `q.jt.desc_j_memo` (`engine/sem/java_ty.blood:340`, `engine/sem/java_attr.blood:2044, 2051`), and `q.jt.desc_memo` (`engine/sem/java_ty.blood:345`, `engine/sem/java_attr.blood:2087, 2094`) all cache `JTy id -> erased descriptor str` separately.
    - `Q.jty_desc` also round-trips through `q.jty_to(t)` -> `q.jattr_desc(ty)` instead of calling `q.jattr_desc_j(t)`.

14. **`JGenMemo.trim` never clears `open` when `open.len() > limit` and `meths` is small**
    - `engine/sem/java_gen.blood:27`
    - `if m.meths.len() > limit * 8 { m.open.clear(); m.meths.clear() }`. Many classes with 0 open methods (marker interfaces, empty classes, static/private-only helpers) grow `m.open` unboundedly while `m.meths` stays below `limit * 8` (which is `limit * 32` when invoked from `JPool.trim` at `engine/sem/java_ty.blood:536`).

15. **`Q.java_open_methods` scans all symbols in the file per type**
    - `engine/sem/java_gen.blood:103-108`
    - Iterates `0..file.syms.len()` on each uncached type `u`, making cold scans quadratic in files with many nested types.

16. **`Q.java_class` clones `dotted` on every cache lookup (including hits)**
    - `engine/sem/java.blood:446-448`
    - Constructs `ClassKey { dotted: dotted.clone(), near }` unconditionally when `can_cache` is true, even on a hit.

17. **`Q.java_params_erased` interns `ids` into `q.jt.lists` even when `!sure` or `!can_cache`**
    - `engine/sem/java_gen.blood:91-94`
    - `q.jt.list(ids.view_of())` runs before checking `can_cache && sure` (minor pool growth for uncacheable results).

18. **`ClassFacts.has_hidden` linearly scans `t.hidden`**
    - `engine/idx/class_facts.blood:157`
    - Exact byte comparison (`cf_bytes_eq_str`, no hash collisions), scanning all hidden entries of the unit per call.

## Verification Checklist

| Area | Status | Notes |
| --- | --- | --- |
| `Q.java_open_methods` vs `can_override` (`relate.blood:44-67`) | Mostly sound | Filters `S_STATIC \| S_PRIVATE` and `K_CTOR` matching `relate.blood:49`; keeps package-private methods (callers must check package visibility via `java_open`/`java_pkg_inherited`/`java_pkg_override_chain`) and `final` methods; does not include `ClassFacts.hidden` bridges (callers must check `ClassFacts`); admits `K_FUNC` (Finding 4). |
| `Q.java_params_erased` / `Q.java_sig_erased` on generics, varargs, wildcards, inner classes, type vars | Sound with caveats | Varargs become `array(...)` via `java_params_of` (`java_type_at:5474-5484`); `final`, `@Anno`, C-style array dims, receiver params (`syn/java.blood:673`) handled; `List<T>`, `T`, `T[]`, `T...`, `Outer<T>.Inner` set `plain = false` via `ty_needs_sub` (`java_ty.blood:849-853`); `List<? extends Number>`, `List<?>`, `String...`, `int[]...` erase cleanly with `plain = true`; `List<? super Integer>` sets `plain = false` (conservatively safe); inner class `T` resolves to enclosing generic owner's `T` bound; cyclic `T extends T` stops at `q.over(14)` -> `JT_UNK` (not cached). Caveats: Findings 2, 3, 8. |
| `ClassFacts.has_hidden` collision/hash/name handling | Sound on collisions | Uses exact length + byte-by-byte comparison (`cf_bytes_eq_str`, `class_facts.blood:147-151`); no hashing, so no hash collisions. Checks `h.0 == own`, `name`, and `desc` independently (no concatenation ambiguity). `jar.blood:364-367` prints each class's methods before recursing into nested classes, so `t.last` stays accurate. Caveat: `ACC_STATIC` synthetics included (Finding 12). |
| `JGenMemo.trim` / `doubt` / `tired` / `fuel` / `rung` guards | Guards sound on `descs`, `params`, `rets` | All three check `!q.tired && !q.jt.tired` on lookup and insert, and check `q.missed == missed && !doubt && !q.doubt && !q.tired && !q.jt.tired && q.fuel > 0 && !q.rung()` on insert. `open` and `meths` are cleared together in `JGenMemo.trim` so offsets cannot dangle. Caveat: Finding 14. |
| `desc_j_memo` / `erased_j_memo` / `desc_memo` / `class_memo` invalidation (`java_ty.blood:518-522, 536`, `ty.blood:422-430, 475-480`) | Mostly sound | All five cleared by `JPool.trim(limit)` at `limit * 4`, dropped by `Q.inherit` when `old.tired \|\| old.jt.tired \|\| !old.want.is_empty() \|\| old.batch_missed \|\| old.jt.nodes.len() >= limit * 12`, and dropped by `Q.java_reset` when `q.tired \|\| q.jt.tired \|\| q.jt.nodes.len() >= limit * 12`. `StepKept` does not retain `JPool`. Caveats: Findings 7, 8, 9, 10, 11. |
