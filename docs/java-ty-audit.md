# Audit of `engine/sem/java_ty.blood` (JLS Chapters 4, 5, 15.12, 15.25)

## Scope & Method

Pure-authoring static audit of `engine/sem/java_ty.blood` (1048 lines) and its direct callers in `engine/sem/java.blood`, `engine/sem/java_ex.blood`, `engine/sem/java_over.blood`, `engine/sem/java_infer.blood`, `engine/sem/java_check.blood`, `engine/sem/relate.blood`, and `engine/sem/ty.blood`. Checked against the Java Language Specification (JLS) Chapters 4, 5, 15.12, and 15.25 only.

Areas audited:
- Type representation (`JTyNode`, `JT_*`, `JK_*`, `JTF_*`, `Q.jty_from`, `Q.jty_to`)
- Substitution (`JPool.subst` vs `java_subst`)
- Erasure (`Q.jty_erased`, `ty_needs_sub`, `Q.java_psig_meta_compute`)
- Capture conversion & wildcard containment (`W_EXTENDS`, `W_SUPER`, `W_LOWER`, `W_MIXED`, `ptr == 1`)
- LUB / GLB and intersection types (`JPool.inter`, `Q.jty_from("&")`, `Q.java_lub*` boundary)
- Raw types (`JCandJ.raw`, `Q.java_same_params_j` boundary)
- Boxing / unboxing & `java.lang.*` lookup (`Q.jty_boxed`, `Q.jty_unboxed`, `Q.jty_is_java`, `Q.java_lang_j`)
- Array / primitive conversions (`jty_rank_of`, `JPool.array`, `JPool.with_w`)
- `TY_VAR` / `TY_POLY` handling (`INF_V`, `INF_C`, `NOWHERE`, `Q.java_tparams_range`, `Q.jty_var_name`)
- Caching, hashing, equality keys, and pool lifecycle (`JPool.next_file`, `JPool.trim`, memo tables, `Q.java_imports`)

Note on `TY_POLY` and GLB:
- `TY_POLY` does not exist in `engine/sem/ty.blood` or `engine/sem/java_ty.blood`; poly expressions are tracked via AST node kinds (`J_LAMBDA`, `J_MREF`, `J_COND`, `J_SWITCH`), `Q.ja_polyc`, and `JArgJ.shape`, not as a type kind.
- No GLB helper exists in `engine/sem/java_ty.blood` or `engine/sem/java.blood`; `Q.java_lub*` lives in `engine/sem/java.blood:5523-5723` (outside `java_ty.blood`).

## Overlap with Existing Branches

- **`fix/3e-ls-java-imports-fixes` (`b384b81b`)** modifies `engine/sem/java_ty.blood` lines `110-128` (`JavaImports`, `JavaImports.new`) and lines `1031-1039` (`Q.java_imports`) to add `type_exact_dup: Map<u32, Vec<u32>>`, plus `engine/sem/java.blood`. Avoid editing those line ranges in follow-up fixes from this audit (see **L-1**).
- **`fix/3e-ls-ty-known-infer-fix` (`73272da3`)** modifies `engine/sem/ty.blood` lines `43-47` (`Ty.known`, rejecting `r.file == NONE` for `TY_INST`/`TY_TYPE`/`TY_FUNC`) and `engine/sem/java_infer.blood` lines `1856-1863` (`Q.ja_plain_call`). It does not touch `engine/sem/java_ty.blood`. Importantly, `Ty.known` still returns `true` for `TY_VAR` with `r.file == NONE` (`INF_V`, `INF_C`, `NOWHERE`), so finding **H-1** remains active even after `73272da3`.

---

## Summary Table

| ID | Severity | Location | Topic |
|---|---|---|---|
| H-1 | High | `engine/sem/java_ty.blood:774-777` (callers `java_ex.blood:439-452, 655-668, 734-748`) | `INF_V`/`INF_C`/`NOWHERE` `TY_VAR`s collapse to `JT_UNK` and poison relation memos |
| H-2 | High | `engine/sem/java_ty.blood:693-707` (and `java.blood:583-595`) | `JPool.subst` collapses nested `? extends (? extends A)` / `? super (? super A)` instead of capturing |
| H-3 | High | `engine/sem/java_ty.blood:663-666, 693-711` (and `java_ex.blood:532, 555-562`) | No capture conversion (`JK_CAP`): `subst` produces illegal wildcard array types `(? super T)[]` / `(? extends T)[]` |
| M-1 | Med | `engine/sem/java_ty.blood:553-561` (vs `java.blood:470-485`) | `Q.java_lang_j` uses a different L1 slot hash and omits `h != 0` guard |
| M-2 | Med | `engine/sem/java_ty.blood:673-678` | `JPool.with_w` can clone seeded `id <= JT_NULL` (`JK_PRIM`/`JK_VOID`/`JK_NULL`) into non-seeded IDs |
| M-3 | Med | `engine/sem/java_ty.blood:680` (vs `java.blood:3402-3407`) | `JPool.plain` strips `W_MIXED`, diverging from `java_plain` |
| M-4 | Med | `engine/sem/java_ty.blood:746` | Non-zero `JK_UNK` for wildcard-marked `TY_UNKNOWN` bypasses `id == JT_UNK` checks |
| M-5 | Med | `engine/sem/java_ty.blood:783-786, 668-671` | `JK_INTER` intersection types are not canonicalized or validated |
| M-6 | Med | `engine/sem/java_ty.blood:546-550` | `Q.jty_is_java` omits `parent == NONE` and `n.w == 0` checks |
| M-7 | Med | `engine/sem/java_ty.blood:814-837` | `Q.jty_erased` leaves `TY_VAR`, `"&"`, and `? super T` unerased/miserased |
| M-8 | Med | `engine/sem/java_ty.blood:911-1006` | Type-parameter scanner drops `$`, ignores comments, and caps ordinals at 200 |
| M-9 | Med | `engine/sem/java_ty.blood:747-791` | `Q.jty_from` / `Q.jty_to` silently drop fields (`name`, `w`, `ptr`, extra `array` args) |
| L-1 | Low | `engine/sem/java_ty.blood:110-128, 1009-1048` | Duplicate non-star type import collision (fixed in `b384b81b`) & 32-bit hash keys |
| L-2 | Low | `engine/sem/java_ty.blood:533-543` | `Q.jty_unboxed` ignores `n.w` and `n.list != 0` |
| L-3 | Low | `engine/sem/java_ty.blood:635-661, 747-777, 911-948` | Missing `r.sym == NONE` guards on `Ref`-carrying constructors and `jty_var_name` |
| L-4 | Low | `engine/sem/java_ty.blood:619-625` | `JTyNode.fl` participates in `Eq`/`Hash` without normalization in `JPool.mk` |
| L-5 | Low | `engine/sem/java_ty.blood:486-510` | `JPool.trim` leaves several growable tables unbounded within a single `Q` batch |
| L-6 | Low | `engine/sem/java_ty.blood:92-104, 141-166, 952-953` | Dead structs (`MemberKey`, `JMemHit`), duplicate parser loop, fragile `NOWHERE` MRU default, `JBloom` 16-bit slice |
| L-7 | Low | `engine/sem/java_ty.blood:839-862` | `java_psig_meta_compute` / `java_same_params_j` rely on `Ref` equality and ignore `q.fuel == 0` in `psig_j_memo`/`sig_j_memo` |

---

## High Severity Findings

### H-1: `INF_V`, `INF_C`, and `NOWHERE` `TY_VAR`s collapse to `JT_UNK` and poison relation memos

- **Function & lines:** `Q.jty_from` (`engine/sem/java_ty.blood:774-777`); callers `Q.java_goes` (`engine/sem/java_ex.blood:439-452`), `Q.java_contains` (`engine/sem/java_ex.blood:655-668`), `Q.java_same` (`engine/sem/java_ex.blood:734-748`). Unfiltered callers include `Q.inf_capture` (`engine/sem/java_infer.blood:131-132`, second branch does not guard `INF_V`) and `engine/sem/java_infer.blood:660`.
- **Trigger Java snippet:**
  ```java
  class Box<T> {}
  <A, B> void f(Box<A> a, Box<B> b) {
      // During inference/capture or with an unresolved type param `Missing`:
      // 1. java_goes(Box<INF_V#0>, Box<INF_V#0>) caches FITS under (Box<JT_UNK>, Box<JT_UNK>)
      // 2. java_goes(Box<INF_V#0>, Box<INF_V#1>) or java_goes(Box<Missing1>, Box<Missing2>)
      //    hits the same key and returns FITS.
  }
  ```
- **JLS citation:** JLS 4.5.1 (Type Arguments of Parameterized Types), JLS 4.10.2 (Subtyping among Class and Interface Types), JLS 18.2 / 18.5 (Type Inference variables are distinct identities).
- **Expected vs actual:** Distinct inference variables (`INF_V = Ref { file: NONE, sym: 7777 }`), capture variables (`INF_C = Ref { file: NONE, sym: 7778 }`), unresolved type variables (`NOWHERE = Ref { file: NONE, sym: NONE }`), and `TY_UNKNOWN` must never alias in memo keys. Actually, `Q.jty_from` maps every `TY_VAR` with `t.r.file == NONE` to `JT_UNK` (`0`). When wrapped inside `TY_INST` (e.g. `Box<INF_V#0>`), `jty_from` returns a valid non-zero `JK_INST` id with `fl = JTF_UNK` that is shared by all such types. Because `goes_memo`, `contains_memo`, and `same_memo` do not check `(q.jt.g(id).fl & JTF_UNK) == 0` (even `java_same:737` only checks `JTF_UNK` on the fast `aid == bid` branch before still consulting/inserting `same_memo` on lines `739`/`747`), a `FITS` (or `MISFIT`) result for one pair poisons unrelated pairs.
- **Recommended minimal fix:** In `java_ex.blood` (note: separate from `java_ty.blood`), guard `use_memo` in `java_goes` (`:441`), `java_contains` (`:657`), and `java_same` (`:736`) with `(q.jt.g(tid).fl & JTF_UNK) == 0 && (q.jt.g(fid).fl & JTF_UNK) == 0` (and likewise in `java_goes_j:407`, `java_same_j:707`). Optionally, in `java_ty.blood:774-777`, preserve `INF_V`/`INF_C` distinction only if `JPool` gains dedicated non-`Ref` sentinel handling without indexing `q.w.x.sym`.
- **Branch overlap:** None with `b384b81b`. Complements `73272da3` (which touched `Ty.known` in `ty.blood`, not `TY_VAR` with `r.file == NONE`).

### H-2: `JPool.subst` unsafely collapses nested `? extends (? extends A)` and `? super (? super A)`

- **Function & lines:** `JPool.subst` (`engine/sem/java_ty.blood:693-707`, specifically line `703`); identical logic in `java_subst` (`engine/sem/java.blood:583-595`, line `588`).
- **Trigger Java snippet:**
  ```java
  import java.util.List;
  class Box<T> {
      void copy(List<? extends T> src) {}
      void add(List<? super T> dst) {}
  }
  void test(Box<? extends Number> b1, Box<? super Number> b2, List<Number> nums) {
      b1.copy(nums); // MUST be rejected: capture CAP#1 <: Number, List<Number> !<: List<? extends CAP#1>
      b2.add(nums);  // MUST be rejected: Number <: CAP#2, List<Number> !<: List<? super CAP#2>
  }
  ```
- **JLS citation:** JLS 5.1.10 (Capture Conversion), JLS 4.5.1 (Type Arguments and Wildcards), JLS 4.10.2 (Subtyping among Class and Interface Types), JLS 15.12.2 (Compile-Time Step 2: Determine Method Signature).
- **Expected vs actual:** By JLS 5.1.10, `b1` is captured as `Box<CAP#1>` with `CAP#1 <: Number`, so `copy` requires `List<? extends CAP#1>`; `List<Number>` is NOT assignable (e.g., `b1` may hold `Box<Integer>`). Likewise `b2` is captured as `Box<CAP#2>` with `Number <: CAP#2`, so `add` requires `List<? super CAP#2>`; `List<Number>` is NOT assignable (e.g., `b2` may hold `Box<Object>`). Actually, `JPool.subst` line `703` sets `nw = n.w` when `aw == n.w`, collapsing `? extends (? extends Number)` to `? extends Number` and `? super (? super Number)` to `? super Number`. That is only sound in covariant positions (like supertype projection of `D<? extends Number> extends List<? extends Number>`), NOT in invariant/parameter positions — so both invalid calls are wrongly accepted.
- **Recommended minimal fix:** When `aw == n.w` and `n.w` is `W_EXTENDS` or `W_SUPER` inside a non-covariant/member-signature substitution, either represent captured type arguments explicitly or downgrade `nw` to `W_MIXED` (or use a `covariant: bool` parameter on `subst` so supertype projection retains `n.w` while member-parameter substitution yields `W_MIXED`).
- **Branch overlap:** None.

### H-3: Missing capture conversion (`JK_CAP`) allows `JPool.subst` to build illegal wildcard array types

- **Function & lines:** `JPool.array` (`engine/sem/java_ty.blood:663-666`) and `JPool.subst` (`engine/sem/java_ty.blood:708-711`); interacting caller `Q.java_goes_in` (`engine/sem/java_ex.blood:532, 555-562`).
- **Trigger Java snippet:**
  ```java
  class Box<T> {
      T[] toArray() { return null; }
  }
  void test(Box<? super Number> b) {
      Number[] xs = b.toArray(); // MUST be rejected: toArray() returns CAP#1[] where Number <: CAP#1 <: Object
  }
  ```
- **JLS citation:** JLS 10.1 (Array Types — wildcard types are not permitted as array component types), JLS 5.1.10 (Capture Conversion), JLS 4.10.3 (Subtyping among Array Types).
- **Expected vs actual:** Because `JTyNode` has no `JK_CAP` variant, `JPool.subst` substitutes `T = ? super Number` directly into `T[]`, calling `p.array(e, n.w)` and producing the illegal type `(? super Number)[]`. `Q.java_goes_in` (`java_ex.blood:555-562`) recurses on `Number` vs `? super Number`; because `java_ex.blood:532` checks `to.w != 0` but not `from.w != 0`, it falls through to `java_below(Number, Number)` and returns `FITS` — wrongly accepting `Number[] xs = b.toArray()`. The same mechanism produces `(? extends String)[]` for `Box<? extends String>.toArray()` and allows `p.array(JT_VOID, 0)`.
- **Recommended minimal fix:** In `JPool.subst` (`java_ty.blood:708-711`), when substituting into `JK_ARRAY` produces an element `e` with `w != 0`, erase/bound `e` for the array element position (for `W_SUPER`, replace with `Object` / `W_EXTENDS` upper bound; for `W_EXTENDS`, strip `W_EXTENDS` since `CAP#1 <: U` makes `CAP#1[] <: U[]` covariant in return position — or mark `UNSURE` via `W_MIXED` if in a contravariant/parameter position). In `JPool.array` (`:663-666`), guard against `elem == JT_VOID`.
- **Branch overlap:** None.

---

## Medium Severity Findings

### M-1: `Q.java_lang_j` uses a different L1 cache slot hash than `Q.java_lang` and omits `h != 0`

- **Function & lines:** `Q.java_lang_j` (`engine/sem/java_ty.blood:553-561`) vs `Q.java_lang` (`engine/sem/java.blood:470-485`).
- **Trigger Java snippet:** Any reference to a `java.lang.*` class whose 32-bit hash `h` has `(h >> 5) & 31 != 0` (most of `java.lang.*`, e.g., `Integer`, `Long`, `String`, `Object`).
- **JLS citation:** N/A (runtime/cache correctness).
- **Expected vs actual:** Both functions share `q.jt.lang_fast_h` / `q.jt.lang_fast_r`. `Q.java_lang` computes `slot = ((h ^ (h >> 5)) & 31).to_u64()` and checks `q.jt.lang_fast_h[slot] == h && h != 0`. `Q.java_lang_j` computes `slot = (h & 31).to_u64()` and checks `q.jt.lang_fast_h[slot] == h` without `&& h != 0`. As a result, `java_lang_j` systematically misses the L1 entry that `java_lang` just populated (and would return `JT_UNK` immediately if `h == 0` hits an uninitialized slot holding `NOWHERE`).
- **Recommended minimal fix:** Change `java_ty.blood:555-556` to match `java.blood:472-473`:
  ```blood
  let slot = ((h ^ (h >> 5)) & 31).to_u64()
  if q.jt.lang_fast_h[slot] == h && h != 0 {
  ```
- **Branch overlap:** None.

### M-2: `JPool.with_w` can create non-seeded `JK_PRIM` / `JK_VOID` / `JK_NULL` nodes with `id > JT_NULL`

- **Function & lines:** `JPool.with_w` (`engine/sem/java_ty.blood:673-678`); called from `JPool.subst` (`engine/sem/java_ty.blood:704`). Consumers assuming `id <= JT_NULL` for primitives/void/null include `jty_rank_of` (`:518-525`), `Q.jty_unboxed` (`:534`), `Q.jty_is_java` (`:547`), `Q.jty_boxed` (`:565`), `JPool.subst` (`:694`).
- **Trigger Java snippet:** Malformed/error-recovery generic code where a primitive type id reaches `JPool.subst` at a wildcarded `JK_VAR` position (e.g., `class Box<T> { void f(List<? extends T> x); }` instantiated with `int` or error-recovered `T`).
- **JLS citation:** JLS 4.5.1 (primitive types cannot be type arguments; error recovery must not corrupt pool invariants).
- **Expected vs actual:** `id <= JT_NULL` (`0..10`) is an invariant relied upon by `jty_rank_of`, `jty_boxed`, `jty_unboxed`, and `subst`. `JPool.with_w` clones `p.nodes[id]` and assigns `n.w = w` even when `id <= JT_NULL`, interning a new `JK_PRIM` node with `id > JT_NULL`. `jty_rank_of` then returns `99` (non-primitive!) for that id, and `jty_to` (`:870`) silently drops `n.w`.
- **Recommended minimal fix:** Add `if id <= JT_NULL { return id }` at the top of `JPool.with_w` (`:674`), and clear `n.aux = 0` if `n.k == JK_INST && n.aux == 1` when `w != W_EXTENDS` (see **M-9**).
- **Branch overlap:** None.

### M-3: `JPool.plain` strips `W_MIXED`, diverging from `java_plain`

- **Function & lines:** `JPool.plain` (`engine/sem/java_ty.blood:680`) vs `java_plain` (`engine/sem/java.blood:3402-3407`).
- **Trigger Java snippet:** Any caller of `JPool.plain` on a node whose `w == W_MIXED` (e.g., produced by substituting `? super A` into `? extends T`). Currently the only caller (`engine/sem/java_over.blood:1648`) guards `if q.jt.g(t).w == W_SUPER`, so it is latent today.
- **JLS citation:** JLS 4.5.1 / 5.1.10 (conflicting/mixed wildcard bounds are uncertain, not exact invariant types).
- **Expected vs actual:** `java_plain` explicitly keeps `W_MIXED` intact (`if t.w == 0 || t.w == W_MIXED { return t.clone() }`). `JPool.plain` unconditionally calls `p.with_w(id, 0)`, turning an uncertain `W_MIXED` argument into an exact invariant type.
- **Recommended minimal fix:** Change `JPool.plain` to:
  ```blood
  @inline pub fn JPool.plain(mut p: JPool, id: u32) -> u32 {
      let w = p.nodes[id.to_u64()].w
      if w == 0 || w == W_MIXED { id } else { p.with_w(id, 0) }
  }
  ```
- **Branch overlap:** None.

### M-4: Non-zero `JK_UNK` for wildcard-marked `TY_UNKNOWN` fools `id == JT_UNK` / `id != JT_UNK` checks

- **Function & lines:** `Q.jty_from` (`engine/sem/java_ty.blood:746`); callers checking `!= JT_UNK` / `== JT_UNK` instead of `q.jt.known(id)` include `JPool.subst` (`:701`), `java_ex.blood:441, 657, 736`, `java_over.blood:1854, 2150`, `java_check.blood:1357, 2542, 2609`.
- **Trigger Java snippet:** Any unresolved type argument written with a wildcard, e.g., `List<? extends MissingType>` or `List<? super MissingType>`.
- **JLS citation:** N/A (internal type-representation invariant; unknown types must never emit diagnostics or poison caches).
- **Expected vs actual:** Line `3` documents `0 = unknown`. Line `746` allocates a new non-zero `id` (`> JT_NULL`) with `k: JK_UNK, w: t.w, fl: JTF_UNK` whenever `t.w != 0`. Callers comparing `id != JT_UNK` treat it as a known type. For example, `java_ex.blood:441` (`if tid == JT_UNK || fid == JT_UNK`) fails to bail out for a wildcard-unknown id.
- **Recommended minimal fix:** Either return `JT_UNK` in `Q.jty_from` line `746` (if no caller needs `w` on an unknown type), or audit the `== JT_UNK` / `!= JT_UNK` call sites above to use `!q.jt.known(id)` / `q.jt.known(id)` and also check `(fl & JTF_UNK) == 0`.
- **Branch overlap:** None.

### M-5: Intersection types (`JK_INTER`) are not canonicalized and do not preserve/validate JLS 4.9 invariants

- **Function & lines:** `JPool.inter` (`engine/sem/java_ty.blood:668-671`), `Q.jty_from` (`engine/sem/java_ty.blood:783-786`).
- **Trigger Java snippet:**
  ```java
  interface A {}
  interface B {}
  <T extends A & B, U extends B & A> void f(T t, U u) {}
  // or conditional expression LUB producing (A & B) vs (B & A) or (A & A)
  ```
- **JLS citation:** JLS 4.9 (Intersection Types), JLS 4.6 (Type Erasure — erasure of `T1 & ... & Tn` is `|T1|`), JLS 15.25 (Conditional Operator LUB).
- **Expected vs actual:** `Q.jty_from` interns `t.args` verbatim in `JPool.inter`:
  - Duplicates (`A & A`) are not removed.
  - Nested intersections (`(A & B) & C`) are not flattened.
  - Single-member (`&(A)`) and empty (`&()`) intersections are not unwrapped/rejected.
  - Reordered interface bounds (`A & B` vs `B & A`) receive distinct `JTy` IDs, causing memo misses and identity mismatches.
  - Note: when sorting to canonicalize, the leftmost bound (`t.args[0]`) must stay first if it is a class type (or in general to preserve erasure `|T1|` per JLS 4.6/4.9).
- **Recommended minimal fix:** In `JPool.inter`, return `JT_UNK` for empty lists, return the sole element for length-1 lists, flatten nested `JK_INTER` nodes, deduplicate preserving first occurrence (keeping the class/first bound at index 0), and sort only the trailing interface members by `(file, sym, list)` or `u32` id.
- **Branch overlap:** None.

### M-6: `Q.jty_is_java` omits `parent == NONE` and `n.w == 0` checks

- **Function & lines:** `Q.jty_is_java` (`engine/sem/java_ty.blood:546-550`). Callers without a `w == 0` guard include `engine/sem/java_check.blood:965, 1070, 1357` (string concatenation, constant expression, compound `+=`).
- **Trigger Java snippet:**
  ```java
  package java.lang;
  class Holder {
      static class String {}
  }
  // Holder.String satisfies pkg_h == JAVA_LANG && sym.h == hash("String")
  // Also `? extends String` satisfies jty_is_java(id, JV_STRING)
  ```
- **JLS citation:** JLS 4.3.3 (`java.lang.String`), JLS 4.3.2 (`java.lang.Object`), JLS 15.18.1 (String Concatenation Operator `+`).
- **Expected vs actual:** Unlike `Q.jty_unboxed` (`:539`), `Q.jty_is_java` does not verify `q.w.x.sym(r).parent == NONE` or `n.w == 0`. A nested type `java.lang.Outer.String` (or wildcard-marked `? extends String`) is misclassified as `java.lang.String`, and similarly for `Object` if a caller does not pre-check `n.w == 0`.
- **Recommended minimal fix:** Add `n.w == 0 &&` and `q.w.x.sym(r).parent == NONE &&` in `Q.jty_is_java` (and mirror `parent == NONE` in `Q.is_java` at `java_ex.blood:193`).
- **Branch overlap:** None.

### M-7: `Q.jty_erased` is incomplete for JLS 4.6 erasure (`TY_VAR`, `"&"`, `? super T`)

- **Function & lines:** `Q.jty_erased` (`engine/sem/java_ty.blood:814-837`).
- **Trigger Java snippet:** Direct call to `pub fn Q.jty_erased` on `T` (`TY_VAR`), `T[]`, `ClassA & IfaceB`, or `? super String` (`TY_INST` with `w == W_SUPER`). Currently its sole caller `Q.java_psig_meta_compute` (`:839-862`) filters out `TY_VAR` and `W_SUPER` via `ty_needs_sub` (`:808-812`), and treats `JT_UNK` as "bail out", so this is a latent API trap.
- **JLS citation:** JLS 4.6 (Type Erasure).
- **Expected vs actual:**
  - Erasure of a type variable `T` is the erasure of its leftmost bound (`Object` if unbounded); `jty_erased` returns `JT_UNK`.
  - Erasure of an intersection type `T1 & ... & Tn` is `|T1|`; `jty_erased` returns `JT_UNK`.
  - Erasure of `TY_BUILTIN "array"` containing `TY_VAR` or `"&"` returns `JT_UNK`.
  - For `TY_INST` with `t.w == W_SUPER`, `jty_erased` drops `t.w` and returns `String` instead of `Object` (if called directly outside `java_psig_meta_compute`).
- **Recommended minimal fix:** Document `Q.jty_erased` as partial (for non-substituted parameter signatures only) or handle `W_SUPER` (returning `java_lang_j("Object")`), `"&"` (recursing on `t.args[0]`), and `TY_VAR` (returning erasure of leftmost bound via `q.java_bounds`).
- **Branch overlap:** None.

### M-8: `Q.java_tparams_range` / `Q.jty_var_name` drop `$`, do not skip comments, and cap ordinals at 200

- **Function & lines:** `Q.jty_var_name` (`engine/sem/java_ty.blood:911-948`) and `Q.java_tparams_range` (`engine/sem/java_ty.blood:951-1006`). Same scanning loop exists in `tparam_at` (`engine/sem/java.blood:513-542`). `ident_byte` is defined in `engine/sem/rust.blood:1923`.
- **Trigger Java snippet:**
  ```java
  class A<$T, T$1 extends Comparable<T$1>> {}
  class B</* doc <T> */ U> {}
  class C<T0, T1, /* ... */ T200, T201> {}
  ```
- **JLS citation:** JLS 3.8 (Identifiers — `$` is a valid Java identifier start and part), JLS 3.7 (Comments), JLS 4.4 / 8.1.2 / 8.4.4 (Type Variables and Type Parameters).
- **Expected vs actual:**
  1. `ident_byte` does not include `'$'`. `<$T>` is parsed as `T`; `<T$1>` is truncated to `T`. Type-parameter lookup fails and falls back to `Ty { k: TY_VAR, r: NOWHERE, name: ... }` (`java.blood:5227`), which then hits **H-1**.
  2. `/* ... */` and `// ...` comments inside `<...>` are not skipped. A word in a leading comment is captured as the type parameter name (setting `want = false`), and `<`, `>`, `(`, `)`, or `,` inside comments corrupts nesting depth `d`.
  3. `if n < 200 { n += 1 }` (lines `943`, `989`) assigns `idx = 200` to every parameter at position ≥ 200, causing collisions in `JPool.var`, `JPool.subst`, `jty_var_name`, and `BoundKey` (`bounds_memo`).
- **Recommended minimal fix:** Use a Java-specific `java_ident_byte(c)` helper that adds `c == '$'` in `java_tparams_range`, `jty_var_name`, and `tparam_at`; skip `//...\n` and `/*...*/` comments in the scan loop; raise the cap to `254` (or widen `JTParam.idx` / `JTyNode.aux` / `BoundKey.idx` to `u16` if >255 params must be supported, or return sentinel on overflow instead of aliasing to 200).
- **Branch overlap:** None.

### M-9: `Q.jty_from` / `Q.jty_to` silently drop fields and mishandle `aux == 1` wildcard marker

- **Function & lines:** `Q.jty_from` (`engine/sem/java_ty.blood:744-794`), `Q.jty_to` (`engine/sem/java_ty.blood:865-909`), `JPool.subst` (`:701-705`), `JPool.with_w` (`:673-678`).
- **Trigger Java snippet:**
  - `TY_INST` with `t.name.len() > 0` (dropped in `jty_from`, though guarded in `jty_erased:817` and `java_over.blood:2268`).
  - `TY_TYPE` or `TY_FUNC` with `t.w != 0` or `t.ptr != 0` (dropped in `jty_from:765-773`; `n.w` and `n.aux` also dropped in `jty_to:883-891`).
  - `TY_BUILTIN "array"` with `args.len() == 0` (becomes `array[JT_UNK]` on round-trip) or `args.len() > 1` (extra args dropped).
  - Unbounded wildcard `?` (`TY_INST(Object, ptr=1, w=W_EXTENDS)`): when `JPool.subst` or `JPool.with_w` rewrites `w` (e.g. to `W_MIXED`, `W_SUPER`, or `0`), `aux` stays `1`, and some callers (`java_check.blood:1976`, `java_decl.blood:2489`) treat `ptr == 1` as `?` regardless of `w`.
- **JLS citation:** JLS 4.5.1 (Wildcards).
- **Expected vs actual:** Round-tripping through `JPool` should preserve Java-meaningful fields or reject unrepresentable shapes cleanly as `JT_UNK`. Keeping stale `aux == 1` after changing `w` away from `W_EXTENDS` causes inconsistent interpretation between `w == 0` callers and `ptr == 1` callers.
- **Recommended minimal fix:** In `JPool.with_w` (`:673-678`), clear `n.aux = 0` if `n.k == JK_INST && n.aux == 1 && w != W_EXTENDS`. In `Q.jty_from`, check `t.name.len() > 0` on `TY_INST` (returning `JT_UNK`, matching `jty_erased:817` and `java_over.blood:2268`), and return `JT_UNK` for `"array"` with `args.len() != 1`.
- **Branch overlap:** None.

---

## Low Severity Findings

### L-1: Duplicate non-star type import collision (already fixed in `b384b81b`) & 32-bit hash keys

- **Function & lines:** `JavaImports` (`engine/sem/java_ty.blood:110-128`), `Q.java_imports` (`engine/sem/java_ty.blood:1009-1048`).
- **Details:** On `main`, `if !imps.type_exact.contains(m.alias_h)` silently discards any second single-type import sharing the same `alias_h` (JLS 7.5.1 — two single-type-import declarations with the same simple name for different types are a compile-time error). **This is already addressed on branch `fix/3e-ls-java-imports-fixes` (`b384b81b`)** via `type_exact_dup: Map<u32, Vec<u32>>`. Separately, `type_exact`, `static_exact`, and `type_stars` key by 32-bit FNV hashes (`alias_h`, `pkg_h`) without verifying raw identifier/package bytes on lookup.
- **Recommended minimal fix:** Do not re-edit lines `110-128` or `1031-1039` in this audit's follow-ups; rely on `b384b81b`.

### L-2: `Q.jty_unboxed` ignores `n.w` and `n.list != 0`

- **Function & lines:** `Q.jty_unboxed` (`engine/sem/java_ty.blood:533-543`).
- **Details:** Mirrors `Q.java_unboxed` (`java_ex.blood:176-183`), checking `n.k == JK_INST`, `pkg_h == JAVA_LANG`, `parent == NONE`, and 32-bit `JV_BOX_HASHES` (correctly excludes `Void` per JLS 5.1.8). If a wildcard-marked boxed type (e.g. `? extends Integer`, `? super Integer`) or malformed parameterized `Integer<T>` reaches `jty_unboxed`, it unboxes to `JT_INT` without checking `n.w == 0 && n.list == 0`.
- **Recommended minimal fix:** Add `if n.w != 0 || n.list != 0 { return id }` (if callers do not intentionally unbox wildcarded box types).

### L-3: Missing `r.sym == NONE` guards on `Ref`-carrying constructors and `Q.jty_var_name`

- **Function & lines:** `JPool.inst` (`:635-648`), `JPool.ty_of` (`:650-652`), `JPool.func` (`:654-657`), `JPool.var` (`:659-661`), `Q.jty_from` (`:747-777`), `Q.jty_erased` (`:816-823`), `Q.jty_var_name` (`:911-948`).
- **Details:** Only `r.file == NONE` is checked (and `ty_of`/`func`/`var`/`jty_var_name` check neither). If a malformed `Ref` with `file != NONE && sym == NONE` enters the pool, downstream calls to `q.w.x.sym(r)` (in `jty_unboxed`, `jty_is_java`, `jty_var_name`) index out of bounds.
- **Recommended minimal fix:** Guard `r.file == NONE || r.sym == NONE` consistently (matching `java_arity` at `java.blood:560`, `java_bounds` at `java.blood:634`, and `java_cls_bloom` at `java.blood:981`).

### L-4: `JTyNode.fl` participates in `Eq` and `Hash` without normalization in `JPool.mk`

- **Function & lines:** `JTyNode` (`engine/sem/java_ty.blood:37-50`), `JPool.mk` (`engine/sem/java_ty.blood:619-625`).
- **Details:** Every current construction site derives `fl` consistently via `list_flags` / `JTF_VAR` / `JTF_UNK`, so no active bug was found. However, because `fl` is derived metadata included in `@derive(Copy, Eq, Hash)`, any future caller that constructs a `JTyNode` with stale `fl` will silently intern a duplicate `JTy` id for the same type.
- **Recommended minimal fix:** Keep `JTyNode` construction restricted to `JPool` smart constructors or assert/recompute `fl` in debug builds.

### L-5: `JPool.trim` leaves several growable tables unbounded within a `Q` batch

- **Function & lines:** `JPool.trim` (`engine/sem/java_ty.blood:486-510`).
- **Details:** `trim` clears relation/declaration memos and properly clears coupled pairs (`here_memo`/`refs`, `bounds_memo`/`bounds_apart`, `tp_memo`/`tps`/`tp_r0`/`tp_r1`, `ann_meta`/`ann_meta_miss`, `imps`/`imp_of`). However, `lists`/`lix`, `names`/`name_ix`, `fconst`, `others`, `bins`, `annos`, `file_mod`, `no_build`, `apart`, `mod_ok`, `lang_ref`, and `lombok_files` are only reset when `q.jt.nodes.len() >= limit * 12` (`ty.blood:407, 460`). Also `wline_bloom` (`:499`) is indexed by `World.lines` indices and relies on callers resetting `JPool` whenever `World.lines` is rebuilt.
- **Recommended minimal fix:** Add size thresholds or document the reset contract in `JPool.trim` / `World`.

### L-6: Minor cleanup & robustness notes

- **Unused definitions:** `MemberKey` (`engine/sem/java_ty.blood:92-93`) and `JMemHit` (`engine/sem/java_ty.blood:97-104`) have no references anywhere in `engine/sem/`.
- **Duplicated parser:** `Q.jty_var_name` (`:917-947`) duplicates the scan loop in `Q.java_tparams_range` (`:964-992`) and `tparam_at` (`java.blood:513-542`).
- **Fragile MRU sentinel:** `tp_r0`/`tp_r1` default to `NOWHERE` (`:243, 245`), so `Q.java_tparams_range(NOWHERE)` (`:952`) returns `tp_rng0` `(0, 0)` only by coincidence; guarding `r.file == NONE || r.sym == NONE` makes it explicit.
- **`JBloom` bit usage:** `JBloom.add`/`has` (`:159-166`) use only bits `0..15` of the 32-bit hash (`h & 255` and `(h >> 8) & 255`); mixing upper bits reduces false positives for large classes slightly.

### L-7: `Q.java_psig_meta_compute` and `psig_j_memo` / `sig_j_memo` boundary notes

- **Function & lines:** `Q.java_psig_meta_compute` (`engine/sem/java_ty.blood:839-862`), `Q.java_params_j` (`engine/sem/java_over.blood:1514-1525`), `Q.java_sig_j` (`engine/sem/java_over.blood:1527-1537`).
- **Details:**
  - The bit flags `PSIG_NEEDS_SUB` (`0x80000000`), `PSIG_ERASED_OK` (`0x40000000`), and `PSIG_LIST_MASK` (`0x3FFFFFFF`) are disjoint and bounds-checked.
  - `Q.java_params_j` and `Q.java_sig_j` check `q.missed == missed && !q.doubt && !doubt`, but do not check `q.fuel > 0`; if fuel hits 0 inside `java_sig`, `JT_UNK` can be cached in `sig_j_memo` for the remainder of the current file (it will not survive to the next file if `q.tired` is set).
  - `Q.java_same_params_j` (`java_over.blood:1665`) compares `ma == mb` (list IDs of `jty_erased` results), which relies on `Ref` equality rather than binary name — matching `java_same_erased`, though duplicate definitions of the same class across trees/jars will not compare equal.
- **Recommended minimal fix:** Add `&& q.fuel > 0` to the memo-insert guards in `Q.java_params_j` and `Q.java_sig_j`.
