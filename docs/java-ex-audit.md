# Java Expression & Relation Audit (`engine/sem/java_ex.blood`)

JLS Chapters 4, 5, 14, and 15 audit of `engine/sem/java_ex.blood` (1,203 lines, audited at `main` `6bcdb06d`), covering:
- `java_goes_j` / `java_goes` / `java_goes_in` / `java_below` / `java_contains` / `java_same_j` / `java_same` / `java_casts` / `java_apart`
- `past_ann`, `java_cast`, `java_op`, `java_operand`, `java_ops`, `java_pattern_end`, `java_else`
- wildcard / array / primitive / intersection conversions and `jty_from` callers (`H-1` from `docs/java-ty-audit.md`)
- recursion / fuel / `q.over` / memo cache poisoning / `JT_UNK` collapse / `NONE` bounds checks
- conditional / switch typing, constant narrowing, type display, and record pattern binding types

> **Overlapping branches noted (not yet merged on `main` `6bcdb06d`):**
> - `badcadc7` (`fix/3e-ls-java-ex-fix`) touches `Q.java_goes_in` (`engine/sem/java_ex.blood:501-513`) — overlaps **M-1** (and **H-9** / **M-11**).
> - `fec9e464` rewrites `java_cast` (`engine/sem/java_ex.blood:37-56`) — overlaps **M-8**.
> - `9255f5f9` patches the EOF return in `past_ann` (`engine/sem/java_ex.blood:106`) — overlaps **M-7**.
> - `26c882c2` (`docs/java-ty-audit.md`) records `H-1` (`Q.jty_from` callers in `java_ex.blood`) and `H-3` (`JPool.subst` wildcard arrays interacting with `java_goes_in`) — overlaps **H-1** and **H-4**.

## Summary

| ID | Severity | Location (`engine/sem/java_ex.blood`) | Finding | Overlap |
| --- | --- | --- | --- | --- |
| H-1 | High | `:407-419`, `:437-452`, `:653-668`, `:707-720`, `:732-748` | Nested `JT_UNK` (`INF_V`, `INF_C`, `NOWHERE` `TY_VAR`s) poisons `goes_memo`, `contains_memo`, and `same_memo` | `docs/java-ty-audit.md` `H-1` |
| H-2 | High | `:407-419`, `:437-452`, `:653-668`, `:707-720`, `:732-748` | `goes_memo`, `contains_memo`, and `same_memo` ignore `JTF_VAR` / `q.at_file` / `q.at_sym` | None |
| H-3 | High | `:599`, `:620` (with `:417`, `:450`, `:666`, `:718`, `:746`) | `q.over(12)` depth cutoff returns `UNSURE` without setting `q.cut`, poisoning relation memos | None |
| H-4 | High | `:176-183`, `:514-525`, `:532`, `:537-548`, `:555-562`, `:783-789`, `:810` | Missing `from.w != 0` handling & `java_unboxed` / `java_casts` mishandling of `? super` wildcards | `docs/java-ty-audit.md` `H-3` |
| H-5 | High | `:499`, `:703-706`, `:728-731`, `:754-759`, `:792` | Missing wildcard flag (`.w`) checks in `TY_VAR` / `TY_INST` / array fast paths and `java_same_in` | None |
| H-6 | High | `:760` | `Q.java_same_in` treats all intersection types (`&`) as equal without comparing components | None |
| H-7 | High | `:794-800` | `Q.java_casts` overwrites `MISFIT` with `UNSURE` on multi-bound type variables | None |
| H-8 | High | `:865-881`, `:985-997`, `:1023` | `java_constant` / `java_narrow_const_ok` accept mutable fields, non-const `final` locals, and non-`int` boxed narrowing | None |
| H-9 | High | `:178-180`, `:193`, `:505`, `:508`, `:568-569`, `:587-588`, `:633`, `:828-829`, `:849`, `:853-854`, `:1007`, `:1029`, `:1084`, `:1127`, `:1179` | Unguarded `Ref` indexing (`r.file == NONE` / `r.sym == NONE`) risks out-of-bounds crashes | None |
| M-1 | Med | `:501-513` | Non-enclosing declared `TY_VAR` returns `UNSURE` instead of `FITS` for matching upper bounds | `badcadc7` |
| M-2 | Med | `:683`, `:686`, `:691` | `Q.java_contains_in` violates JLS 4.5.1 for `? super Object` and explicit `? extends Object` | None |
| M-3 | Med | `:592`, `:612` (via `:681`) | Raw-to-parameterized unchecked `FITS` leaks into `java_contains_in` | None |
| M-4 | Med | `:597-605`, `:618-625` | `Q.java_below` wildcard-bound fallback checks `b <: to` without gating on unbounded `?` | None |
| M-5 | Med | `:839-845` | `Q.java_apart` misses disjoint array types, distinct parameterized instantiations, and `? super S` vs `U` | None |
| M-6 | Med | `:813`, `:832` | `Q.java_casts` returns `UNSURE` for intersection types and ignores `S_RECORD`, `sealed`, and distinct superinterface instantiations | None |
| M-7 | Med | `:103-108` | `past_ann` skips arbitrary tokens when `@` is not followed by an identifier and returns `toks.len` on EOF | `9255f5f9` (EOF only) |
| M-8 | Med | `:37-56` | `java_cast` has unsafe bounds/ident checks around `AT`, accepts `void`, and rejects `(Foo) @A Bar::baz` and `(Integer) ++x` | `fec9e464` |
| M-9 | Med | `:1007`, `:1013-1020` | `Q.java_accepts` rejects `int x = cond ? null : 1;` and returns `UNSURE` for lambda/mref assigned to `void` | None |
| M-10 | Med | `:500`, `:533` (vs `:400`, `:404`) | `java_goes_in` diverges from `java_goes_j` for `(Object, TY_TYPE/TY_FUNC)` and `(void, null)` | None |
| M-11 | Med | `:504-511` | `java_goes_in` omits `S_RECORD` and returns `UNSURE` for non-array bounded `TY_VAR` vs array `to` | `badcadc7` |
| M-12 | Med | `:1177`, `:1180-1191` | `java_part_at` returns `Object` for `W_SUPER` record args even when the type param has a tighter upper bound | None |
| M-13 | Med | `:1032-1042`, `:1044-1079` | `java_count_tparams` and `java_tparam_names` split on commas inside annotation argument lists | None |
| L-1 | Low | `:25`, `:28` | `java_op` accepts mismatched `<>=`, `><=`, `<<>=` as assignment operators | None |
| L-2 | Low | `:267`, `:287`, `:303`, `:339`, `:362` | Conditional/switch same-type fast paths ignore `.w`/`.ptr`; invalid `float & float` and `~double` return numeric types | None |
| L-3 | Low | `:312` | `java_term` omits `at == end` adjacency check for postfix `++`/`--` | None |
| L-4 | Low | `:219-225`, `:874` | `java_into` only filters bare non-final fields; `java_constant` mishandles annotated and non-const `final` locals | None |
| L-5 | Low | `:891-893`, `:947-955` | `java_eval_const_int` accepts invalid octal escapes and evaluates `-(-2147483648)` in `i64` | None |
| L-6 | Low | `:780` | `Q.java_casts` returns `UNSURE` instead of `MISFIT` when casting to `void` | None |
| L-7 | Low | `:699-751`, `:763` | `java_same` / `java_same_j` lack `q.burn()` / `q.going` guards and return `UNSURE` for raw vs parameterized | None |
| L-8 | Low | `:637`, `:852`, `:1103`, `:1142` | `same_name` 16-step cap; `java_below` omits `S_RECORD`; `java_show` collapses `? extends Self` to `?` | None |
| L-9 | Low | `:124-131` / `:157-164`, `:482-487`, `:597-605` / `:618-625` | Duplicated loops and sticky `q.cut` on intersection `FITS` (conservative cache miss) | None |

---

## High Severity Findings

### H-1: Nested `JT_UNK` (`INF_V`, `INF_C`, `NOWHERE` `TY_VAR`s) poisons `goes_memo`, `contains_memo`, and `same_memo`

- **Function & lines:** `Q.java_goes_j` (`engine/sem/java_ex.blood:407-419`), `Q.java_goes` (`:437-452`), `Q.java_contains` (`:653-668`), `Q.java_same_j` (`:707-720`), `Q.java_same` (`:732-748`). Callers of `Q.jty_from` (`engine/sem/java_ty.blood:774-777`).
- **Trigger Java snippet:**
  ```java
  class Box<T> {}
  <A, B> void f(Box<A> a, Box<B> b) {
      // With distinct inference vars (INF_V#0, INF_V#1), capture vars (INF_C), or unresolved tyvars (NOWHERE):
      // Query 1: java_goes(Box<INF_V#0>, Box<INF_V#0>) caches FITS under (Box<JT_UNK>, Box<JT_UNK>).
      // Query 2: java_goes(Box<INF_V#0>, Box<INF_V#1>) hits the same key and returns FITS.
  }
  ```
- **JLS citation:** JLS 4.5.1 (Type Arguments of Parameterized Types), JLS 4.10.2 (Subtyping among Class and Interface Types), JLS 18.2 / 18.5 (Distinct inference variable identities).
- **Expected vs actual:** Distinct inference, capture, and unresolved type variables must never alias in memo keys. `Q.jty_from` maps every `TY_VAR` with `r.file == NONE` to `JT_UNK` (`0`), whose seed node (`engine/sem/java_ty.blood:420`) carries `fl = JTF_UNK`. When wrapped inside a `TY_INST` (e.g., `Box<INF_V#0>`), `jty_from` returns a non-zero `JK_INST` id with `fl = JTF_UNK`. `java_goes`, `java_contains`, and `java_same` only check `tid == JT_UNK || fid == JT_UNK`, and `java_goes_j` / `java_same_j` do not guard memo lookup/insert on `JTF_UNK` at all (even `java_same:737` and `java_same_j:709` only check `JTF_UNK` on the `aid == bid` fast path before still hitting `same_memo`).
- **Recommended minimal fix:** Guard `use_memo` in `java_goes_j` (`:407`), `java_goes` (`:441`), `java_contains` (`:657`), `java_same_j` (`:707`), and `java_same` (`:736`) with `(q.jt.g(tid).fl & JTF_UNK) == 0 && (q.jt.g(fid).fl & JTF_UNK) == 0`.
- **Overlap:** Matches `H-1` in `docs/java-ty-audit.md` (commit `26c882c2`).

### H-2: `goes_memo`, `contains_memo`, and `same_memo` ignore `JTF_VAR` / `q.at_file` / `q.at_sym`

- **Function & lines:** `Q.java_goes_j` (`engine/sem/java_ex.blood:407-419`), `Q.java_goes` (`:437-452`), `Q.java_contains` (`:653-668`), `Q.java_same_j` (`:707-720`), `Q.java_same` (`:732-748`); dependent branches `Q.java_goes_in` (`:501`, `:514`, `:530`) and `Q.java_same_in` (`:756`).
- **Trigger Java snippet:**
  ```java
  class Box<T> {}
  class Foo<T> {
      void inside(Box<T> a, Box<String> b) {
          // Inside Foo: java_inside(T.r) == true -> java_goes(Box<String>, Box<T>) caches MISFIT.
      }
      static <U> void call(Foo<U> f, Box<String> b) {
          // Outside Foo's scope (different q.at_sym): java_inside(T.r) == false -> MUST be UNSURE,
          // but hits cached MISFIT from inside().
      }
  }
  ```
- **JLS citation:** JLS 4.4 (Type Variables), JLS 18.2 (Type variables in scope are rigid; out-of-scope method/class type parameters being inferred are flexible).
- **Expected vs actual:** `q.java_inside(v.r)` (`engine/sem/java_over.blood:1146-1154`) depends on `q.at_file` and `q.at_sym`. Those fields change frequently across `java.blood`, `java_decl.blood`, `java_check.blood`, `java_over.blood`, and `java_keep.blood`, but `goes_memo`, `contains_memo`, and `same_memo` are never cleared on scope change (only by `JPool.trim` on size limit). A `MISFIT` cached while inside `Foo<T>` poisons an outside inference query expecting `UNSURE`, and vice versa.
- **Recommended minimal fix:** Include `(q.jt.g(tid).fl & JTF_VAR) == 0 && (q.jt.g(fid).fl & JTF_VAR) == 0` in the `use_memo` guard of all three memoized relations (the `aid == bid && (fl & JTF_UNK) == 0` reflexive fast path in `java_same` / `java_same_j` remains sound even with `JTF_VAR`).

### H-3: `q.over(12)` depth cutoff in `Q.java_below` poisons relation memos with permanent `UNSURE`

- **Function & lines:** `Q.java_below` (`engine/sem/java_ex.blood:599`, `:620`); memo inserts in `Q.java_goes_j` (`:417`), `Q.java_goes` (`:450`), `Q.java_contains` (`:666`), `Q.java_same_j` (`:718`), `Q.java_same` (`:746`).
- **Trigger Java snippet:**
  ```java
  class Box<T extends Number> {}
  // When called while q.nesting > 12 (e.g., deep nested generic call/overload resolution):
  // Q.java_below returns UNSURE via q.over(12), without setting q.cut / q.doubt / q.missed / q.fuel = 0.
  // A subsequent top-level call at q.nesting == 0 hits the memoized UNSURE instead of MISFIT.
  ```
- **JLS citation:** JLS 4.10.2 (Subtyping among Class and Interface Types).
- **Expected vs actual:** `pair_kept` / `pair_holds` (`:459-467`) and the memo-insert guards check `q.missed`, `q.doubt`, `q.fuel`, and `q.cut` — never `q.nesting`. Because `q.over(12)` returns `true` silently when `q.nesting > 12`, the resulting `UNSURE` is stored as a definitive (non-cut) answer with depth bits `0` and reused at shallower depths.
- **Recommended minimal fix:** Either set `q.cut = true` when `q.over(12)` fires (or record `let nesting = q.nesting` / a `q.doubt`-like transient flag, or save/check `q.dep.nest_lo` so memo insertion is skipped whenever `q.over` triggered during the call).

### H-4: Missing `from.w != 0` guards and `java_unboxed` / `java_casts` mishandling of `? super` wildcards

- **Function & lines:** `Q.java_unboxed` (`engine/sem/java_ex.blood:176-183`), `Q.java_goes_in` (`:514-525`, `:532`, `:537-548`, `:555-562`), `Q.java_casts` (`:783-789`, `:810`).
- **Trigger Java snippet:**
  ```java
  class Box<T> {
      T[] toArray() { return null; }
  }
  void test(Box<? super Number> b, Box<? super Integer> bi) {
      Number[] xs = b.toArray(); // MUST be rejected (CAP#1[] !<: Number[])
      // Direct relation calls with un-captured W_SUPER:
      // java_goes(int, ? super Integer)    -> actual: FITS (expected: MISFIT/UNSURE)
      // java_goes(Number, ? super Integer) -> actual: FITS (expected: MISFIT/UNSURE)
      // java_casts(short, ? super Integer) -> actual: MISFIT (expected: FITS, as Object -> Short -> short)
      // java_casts(Integer, ? super String)-> actual: MISFIT (expected: FITS, as Object -> Integer)
  }
  ```
- **JLS citation:** JLS 4.5.1 (Wildcards), JLS 4.10.3 (Array Subtyping), JLS 5.1.8 (Unboxing), JLS 5.1.10 (Capture Conversion), JLS 5.5 (Casting Contexts), JLS 10.1 (Array Types).
- **Expected vs actual:**
  1. `Q.java_goes_in:532` checks `to.w != 0` but not `from.w != 0`, and `:514-525` does not check `from.w != 0` for enclosing `TY_VAR`s. When `JPool.subst` produces `(? super Number)[]` (see `H-3` in `docs/java-ty-audit.md`), `:555-562` recurses to `java_goes(Number, ? super Number)`, which falls through to `java_below(Number, Number)` and returns `FITS`.
  2. `Q.java_unboxed` ignores `t.w`. In `Q.java_goes_in:541`, `java_unboxed(? super Integer)` yields `int` and returns `FITS`. In `Q.java_casts:785-786`, `java_unboxed(? super Integer)` runs *before* line `788`'s `if from.w != 0 { UNSURE }` check, so `(short) (? super Integer)` wrongly returns `MISFIT`.
  3. `Q.java_casts:810` unconditionally clears `from.w = 0`, turning `? super String` into `String` instead of its upper bound `Object`, so `(Integer) (? super String)` wrongly returns `MISFIT`.
- **Recommended minimal fix:**
  - In `Q.java_goes_in:514`, require `from.w == 0` (or return `UNSURE` / use `Object` upper bound for `W_SUPER`).
  - In `Q.java_goes_in:532`, guard `from.w == W_SUPER || from.w == W_LOWER` (return `UNSURE`, or check against `Object` for `W_SUPER`).
  - In `Q.java_unboxed:177`, return `t.clone()` when `t.w != 0 && t.w != W_EXTENDS` (or whenever `t.w != 0`).
  - In `Q.java_casts:810`, replace `W_SUPER` with `q.java_lang("Object")` instead of stripping `w = 0`.
- **Overlap:** Interacts directly with `H-3` in `docs/java-ty-audit.md`.

### H-5: Missing wildcard flag (`.w`) checks in `TY_VAR` / `TY_INST` / array fast paths and `java_same_in`

- **Function & lines:** `Q.java_goes_in` (`engine/sem/java_ex.blood:499`), `Q.java_same_j` (`:703-706`), `Q.java_same` (`:728-731`), `Q.java_same_in` (`:754-759`), `Q.java_casts` (`:792`).
- **Trigger Java snippet:**
  ```java
  class C<T> {
      // java_goes(T, ? super T)          -> actual: FITS (expected: MISFIT/UNSURE)
      // java_same(? extends String, String) -> actual: FITS (expected: MISFIT)
      // java_same(? super String, String)   -> actual: FITS (expected: MISFIT)
      // java_same(String[], ? extends String[]) -> actual: FITS (expected: MISFIT)
  }
  ```
- **JLS citation:** JLS 4.5.1 (Type Arguments of Parameterized Types), JLS 4.10.2 (Subtyping).
- **Expected vs actual:** All five locations compare `.k`, `.r`, and/or `.name` without checking `.w` (or `.ptr` for `TY_VAR`s). As a result, a wildcard-marked type matches an invariant type (or a conflicting wildcard bound).
- **Recommended minimal fix:** Check `to.w == 0 && from.w == 0 || to.w == from.w` at `:499` and `:792` (plus `to.ptr == from.ptr` when `r.file == NONE`); check `an.w == 0 && bn.w == 0` at `:703` and `a.w == 0 && b.w == 0` at `:728`; check `a.w == b.w` at `:755` and `:759`.

### H-6: `Q.java_same_in` treats all intersection types (`&`) as equal without comparing components

- **Function & lines:** `Q.java_same_in` (`engine/sem/java_ex.blood:760`).
- **Trigger Java snippet:**
  ```java
  interface A {} interface B {} interface C {}
  // With intersection types (e.g., from conditional lub or multi-bound tyvars):
  // java_same(A & B, A & C) -> actual: FITS (expected: MISFIT)
  ```
- **JLS citation:** JLS 4.9 (Intersection Types).
- **Expected vs actual:** Intersection types are represented as `TY_BUILTIN` with `name = "&"` and components in `args`. Line `760` checks `if a.k != b.k || a.k == TY_BUILTIN { return if a.k == b.k && a.name == b.name { FITS } else { MISFIT } }`, so any two intersections match solely because both have `name == "&"`.
- **Recommended minimal fix:** Before line `760`, handle `a.is_b("&") && b.is_b("&")` by verifying mutual subtyping (`java_goes(a, b)` and `java_goes(b, a)`) or component-wise equality (order-independent per JLS 4.9).

### H-7: `Q.java_casts` overwrites `MISFIT` with `UNSURE` on multi-bound type variables

- **Function & lines:** `Q.java_casts` (`engine/sem/java_ex.blood:794-800`).
- **Trigger Java snippet:**
  ```java
  interface Unresolved {}
  class Box {}
  <T extends String & Unresolved> void f(T t) {
      Integer x = (Integer) t; // MUST be rejected: String is final and disjoint from Integer
  }
  ```
- **JLS citation:** JLS 5.5 (Casting Contexts), JLS 4.4 (Type Variables — a value of type `T` satisfies *all* bounds simultaneously).
- **Expected vs actual:** Casting `T` to `Integer` is illegal if *any* upper bound of `T` is provably non-castable to `Integer`. Line `798` writes `if g != FITS { o = g }`, so if bound 1 (`String`) yields `MISFIT` and bound 2 (`Unresolved`) yields `UNSURE`, `o` is overwritten with `UNSURE` and the invalid cast is not diagnosed.
- **Recommended minimal fix:** Replace line `798` with `if g == MISFIT { return MISFIT }; if g == UNSURE { o = UNSURE }`.

### H-8: `java_constant` and `java_narrow_const_ok` suppress `type-mismatch` errors for non-constant and illegal boxed narrowing assignments

- **Function & lines:** `Q.java_constant` (`engine/sem/java_ex.blood:865-881`), `Q.java_narrow_const_ok` (`:985-997`), `Q.java_accepts` (`:1023`), callers in `engine/sem/java_decl.blood:3834, 3846`.
- **Trigger Java snippet:**
  ```java
  class C {
      int field = 1;
      void f() {
          byte b1 = field;         // MUST be rejected (non-final field)
          byte b2 = field + 1;     // MUST be rejected (non-final field)
          byte b3 = (field = 1);   // MUST be rejected (assignment is never constant)
          byte b4 = field++;       // MUST be rejected (inc/dec is never constant)
          final int runtime = hashCode();
          byte b5 = runtime;       // MUST be rejected (non-constant initializer)
          Short s = (byte) 1;      // MUST be rejected (JLS 5.2: boxed narrowing only from int)
          Byte b6 = (short) 1;     // MUST be rejected (JLS 5.2)
          Character c = (short) 65;// MUST be rejected (JLS 5.2)
      }
  }
  ```
- **JLS citation:** JLS 4.12.4 (`final` Variables / constant variables), JLS 5.2 (Assignment Contexts), JLS 15.28 (Constant Expressions).
- **Expected vs actual:**
  1. `Q.java_constant` only checks `find_local`; when `v == NONE` (any field, static or instance, final or mutable), it returns `true`. It also fails to reject `=`, compound assignments, `++`, `--`, `->`, `instanceof`, `switch`, and explicit generic calls `Foo.<T>m()`.
  2. When `java_eval_const_int` returns `.None` (for any binary expression, field, or call), `java_narrow_const_ok:996` returns `true`, causing `java_accepts:1023` to downgrade `MISFIT` to `UNSURE` and `java_decl.blood:3834, 3846` to skip diagnostics.
  3. `java_narrow_const_ok:986-989` allows `got` of rank 1..3 (`byte`, `short`, `char`, `int`) even when `to` is a boxed wrapper (`Byte`, `Short`, `Character`). JLS 5.2 permits narrowing+boxing conversion *only* when the source expression has type `int`.
- **Recommended minimal fix:**
  - In `java_constant`, reject assignment/inc/dec/`->`/`instanceof`/`switch` tokens, reject `T.<...>m()` invocations, and reject non-local identifiers unless resolved to a `K_FIELD` with `S_FINAL` (and verify constant initializer where possible, or return `false` conservatively rather than `true` when unknown).
  - In `java_narrow_const_ok`, when `to.k == TY_INST` (boxed `Byte`/`Short`/`Character`), require `got.is_b("int")`.
  - Do not return `true` unconditionally at `:996` for unevaluated expressions unless genuinely confirmed as constant variables.

### H-9: Unguarded `Ref` indexing (`r.file == NONE` / `r.sym == NONE`) risks out-of-bounds crashes

- **Function & lines:** `Q.java_unboxed` (`engine/sem/java_ex.blood:178-180`), `Q.is_java` (`:193`), `Q.java_goes_in` (`:505, 508, 568-569`), `Q.java_below` (`:587-588, 633`), `Q.java_casts` (`:828-829`), `Q.same_name` (`:849, 853-854`), `Q.java_accepts` (`:1007`), `java_is_obj_ref` (`:1029`), `java_outer_prefix` (`:1084`), `Ty.java_show` (`:1127`), `Q.java_part_at` (`:1179`).
- **Trigger Java snippet:** Any `TY_INST` / `TY_TYPE` carrying `NOWHERE` (`Ref { file: NONE, sym: NONE }`) or a malformed `Ref { file: valid, sym: NONE }` passed through expression/relation checking or type formatting (complementing `L-3` in `docs/java-ty-audit.md`).
- **JLS citation:** N/A (internal memory/bounds safety).
- **Expected vs actual:** `q.w.x.files[r.file.to_u64()]` and `q.w.x.sym(r)` assume `r.file != NONE && r.sym != NONE`. Only `java_outer_prefix` (`:1083`) checks this guard; the other listed sites index directly and will trap if a sentinel `Ref` reaches them.
- **Recommended minimal fix:** Add `if r.file == NONE || r.sym == NONE { return ... }` guards at the entry of `java_unboxed`, `is_java`, `java_is_obj_ref`, `same_name`, `Ty.java_show`, and before indexing `box.r` / `b.r` / `to.r` / `from.r` in `java_goes_in`, `java_below`, `java_casts`, `java_accepts`, and `java_part_at`.
- **Overlap:** `badcadc7` guards `from.r.file != NONE && from.r.sym != NONE` for `declared`, but still indexes `box.r` / `b.r` unguarded.

---

## Medium Severity Findings

### M-1: `Q.java_goes_in` returns `UNSURE` instead of `FITS` for non-enclosing declared `TY_VAR` upper bounds

- **Function & lines:** `Q.java_goes_in` (`engine/sem/java_ex.blood:501-513`).
- **Trigger Java snippet:**
  ```java
  class A {
      static <T extends Number> T get() { return null; }
      static void use() {
          Number n = get(); // From outside get(): java_inside(T.r) == false
      }
  }
  ```
- **JLS citation:** JLS 4.4 (Type Variables), JLS 4.10.2 (Subtyping among Class and Interface Types).
- **Expected vs actual:** A declared type parameter `T extends B` is always a subtype of each non-raw upper bound `B` regardless of `q.java_inside(T.r)`. On `main`, lines `501-513` only check disjointness for `MISFIT` and unconditionally return `UNSURE` otherwise.
- **Recommended minimal fix:** Apply `badcadc7` (check `declared && b.known() && b.w == 0 && !self_bound && !raw_to_param && q.java_goes(to, b) == FITS` and return `FITS`).
- **Overlap:** Directly addressed by `badcadc7` (`fix/3e-ls-java-ex-fix`).

### M-2: `Q.java_contains_in` violates JLS 4.5.1 for `? super Object` and explicit `? extends Object`

- **Function & lines:** `Q.java_contains_in` (`engine/sem/java_ex.blood:683`, `:686`, `:691`).
- **Trigger Java snippet:**
  ```java
  import java.util.List;
  void test(List<? super Object> lso, List<? extends String> les, List<?> lw, List<? extends Number> len) {
      List<Object> lo = lso;         // MUST be rejected (JLS 4.5.1: ? super Object !<= Object)
      List<? super Object> a = les;  // MUST be rejected (JLS 4.5.1: ? extends String !<= ? super Object)
      List<? super Object> b = lw;   // MUST be rejected (JLS 4.5.1: ? !<= ? super Object)
  }
  ```
- **JLS citation:** JLS 4.5.1 (Type Arguments of Parameterized Types — containment `<=`).
- **Expected vs actual:**
  1. Line `691` returns `FITS` for `(? super Object) <= Object`, whereas JLS 4.5.1 has no rule allowing a contravariant wildcard to be contained in an invariant type.
  2. Line `686` returns `UNSURE` instead of `MISFIT` for `(? extends X) <= (? super Object)`.
  3. Line `683` checks `b == W_EXTENDS && q.is_java(x, JV_OBJECT)` without checking `from.ptr == 1`, so an explicit `? extends Object` (not unbounded `?`) also yields `UNSURE` instead of `MISFIT` against `? extends Number`.
- **Recommended minimal fix:** Remove `:691` (let it fall through to `:692` `MISFIT`); return `MISFIT` unconditionally at `:686`; require `from.ptr == 1` at `:683`.

### M-3: Raw-to-parameterized unchecked `FITS` in `Q.java_below` leaks into `Q.java_contains_in`

- **Function & lines:** `Q.java_below` (`engine/sem/java_ex.blood:592`, `:612`), called from `Q.java_contains_in` (`:681`).
- **Trigger Java snippet:**
  ```java
  import java.util.List;
  void test(List<List> rawInner) {
      List<? extends List<String>> x = rawInner; // MUST be rejected (unchecked conversion is not subtyping)
  }
  ```
- **JLS citation:** JLS 4.5.1 (Containment uses subtyping, not assignment conversion), JLS 4.10.2 (Subtyping), JLS 5.1.9 (Unchecked Conversion).
- **Expected vs actual:** `java_below:592` and `:612` return `FITS` whenever `from.args.len() != to.args.len()`, conflating top-level unchecked assignment conversion with subtyping. When `java_contains_in:681` tests `List <= ? extends List<String>` via `java_goes`, it wrongly gets `FITS`. Also, wrong-arity parameterized types (e.g., `Map<String>` vs `Map<String, Integer>`) hit the same `!=` branch and return `FITS`.
- **Recommended minimal fix:** Split strict subtyping from top-level unchecked conversion (pass a `bool` or reject `from.args.len() != to.args.len()` when called from `java_contains_in`, and distinguish raw `from.args.len() == 0` from mismatched non-zero arity).

### M-4: `Q.java_below` wildcard-bound fallback checks `b <: to` without gating on unbounded `?`

- **Function & lines:** `Q.java_below` (`engine/sem/java_ex.blood:597-605`, `:618-625`).
- **Trigger Java snippet:**
  ```java
  import java.io.Serializable;
  class Box<T extends Number> {}
  void test(Box<? extends Serializable> b) {
      Box<? extends Number> x = b; // b = Number, java_goes(Number, Number) == FITS -> returns UNSURE instead of MISFIT
  }
  ```
- **JLS citation:** JLS 4.5.1, JLS 4.10.2, JLS 5.1.10.
- **Expected vs actual:** When `java_contains(to.args[i], from.args[i])` returns `MISFIT`, lines `597-605` / `618-625` ignore `from.args[i]`'s actual bound and return `UNSURE` whenever any declared bound `b` of `to.r`'s parameter satisfies `java_goes(java_plain(to.args[i]), b) != MISFIT`. This is only intended for an unbounded wildcard (`from.args[i].ptr == 1`) or `Object` bound intersecting a tighter declared type-parameter bound.
- **Recommended minimal fix:** Gate the fallback on `from.args[i].ptr == 1` (or `q.is_java(from.args[i], JV_OBJECT)`), and factor the duplicated block into a helper.

### M-5: `Q.java_apart` misses disjoint array types, distinct parameterized instantiations, and `? super S` vs `U`

- **Function & lines:** `Q.java_apart` (`engine/sem/java_ex.blood:838-845`), called from `Q.java_casts` (`:824`).
- **Trigger Java snippet:**
  ```java
  import java.util.List;
  import java.util.Set;
  void test(Set<List<String>> a, List<String[]> b, List<Integer> c) {
      Set<List<Integer>> y = (Set<List<Integer>>) (Set<?>) a;
      List<Integer[]> z = (List<Integer[]>) (List<?>) b;
      List<? super String> w = (List<? super String>) (List<?>) c; // MUST be rejected (String !<: Integer)
  }
  ```
- **JLS citation:** JLS 5.1.6.1 (Allowed Narrowing Reference Conversion — provably distinct parameterized types), JLS 4.5.1.
- **Expected vs actual:**
  1. Line `840` returns `false` when `a` and `b` are array types (`TY_BUILTIN("array")`), failing to reject `List<String[]>` cast to `List<Integer[]>`.
  2. Line `840` checks `a.r != b.r`, returning `false` for `List<String>` vs `List<Integer>` (same `r`, disjoint type arguments).
  3. Line `841` returns `false` whenever either argument is `W_SUPER`, failing to reject `List<? super String>` cast to `List<Integer>` (provably distinct because `String` is not a subtype of `Integer`).
- **Recommended minimal fix:** For two invariant arguments (`w == 0`), delegate to `q.java_casts(a, b) == MISFIT` (handling arrays and nested type arguments) or check `q.java_apart` recursively when `a.r == b.r`. For one `W_SUPER` argument `S` and one invariant argument `U`, return `true` when `q.java_goes(U, S) == MISFIT` (and note `W_SUPER` vs `W_EXTENDS` is apart when `S` is not a subtype of `U`).

### M-6: `Q.java_casts` returns `UNSURE` for intersection types and misses `S_RECORD`, `sealed`, and distinct superinterface instantiations

- **Function & lines:** `Q.java_casts` (`engine/sem/java_ex.blood:813`, `:828-832`).
- **Trigger Java snippet:**
  ```java
  interface I extends Comparable<String> {}
  interface J extends Comparable<Integer> {}
  void test(I i) {
      J j = (J) i; // MUST be rejected (JLS 5.1.6.1: I and J inherit distinct Comparable instantiations)
  }
  ```
- **JLS citation:** JLS 5.1.6.1 (Allowed Narrowing Reference Conversion), JLS 4.9 (Intersection Types).
- **Expected vs actual:**
  - Line `813` returns `UNSURE` whenever `to` or `from` is `TY_BUILTIN("&")` (intersection type) instead of checking components (`from` intersection requires at least one part? Actually in JLS 5.5, casting an intersection `A & B` to `T` is allowed if `A` and `B` are not disjoint from `T`; casting `from` to `A & B` requires `from` castable to every part).
  - Lines `828-832` accept any unrelated interface-to-interface or non-final-class-to-interface cast without checking whether the two types inherit provably distinct parameterizations of a common supertype (or `sealed` permits restrictions).
  - (Also note `java_fixed` at `:835` already handles `S_RECORD`, unlike `java_goes_in:508` and `java_below:637`.)
- **Recommended minimal fix:** Handle `to.is_b("&")` / `from.is_b("&")` before line `813`; for `:832`, compare shared parameterized supertypes in `java_line(to.r)` and `java_line(from.r)` with `java_apart`.

### M-7: `past_ann` skips arbitrary tokens after a bare `@` and returns `toks.len` at EOF

- **Function & lines:** `past_ann` (`engine/sem/java_ex.blood:103-108`).
- **Trigger Java snippet:**
  ```java
  // Malformed/incomplete annotation while editing:
  void f(@) {}        // past_ann skips ')' and returns index after ')'!
  void g(int x = @) {}// skips ')' and corrupts enclosing group scanning
  ```
- **JLS citation:** JLS 9.7 (Annotations).
- **Expected vs actual:** `past_ann` unconditionally sets `k = i + 2` without checking `i + 1 < toks.len && toks[i + 1].kind == T_IDENT` (or even `is_punct(toks[i], AT)`). Callers in `java_ex.blood` (`:41`, `:46`, `:78`, `:79`, `:146`), `java.blood` (`:720`, `:5131`, `:5143`, `:5169`), `java_anno.blood`, and `java_check.blood` do not all pre-check `T_IDENT`. On `main`, line `106` also returns `toks.len` instead of the `T_EOF` index when `k >= toks.len`.
- **Recommended minimal fix:** Guard with `if i + 1 >= toks.len || toks[i + 1].kind != T_IDENT { return i + 1 }` and return `toks.len - 1` when the last token is `T_EOF` (per `9255f5f9`).
- **Overlap:** `9255f5f9` fixes only line `106` (the `T_EOF` return), not the missing `T_IDENT` guard.

### M-8: `java_cast` has unsafe bounds/ident checks around `AT`, accepts `void`, and rejects `(Foo) @A Bar::baz` and `(Integer) ++x`

- **Function & lines:** `java_cast` (`engine/sem/java_ex.blood:37-56`).
- **Trigger Java snippet:**
  ```java
  void test(Integer x) {
      Object a = (Object) ++x;          // valid JLS 15.16 (PreIncrementExpression)
      Runnable r = (Runnable) @A Foo::m;// valid annotated method ref receiver
      // Malformed: (void) x            // wrongly treated as primitive cast
      // Malformed: (@) x               // unguarded toks[k] after past_ann
  }
  ```
- **JLS citation:** JLS 15.16 (Cast Expressions — `UnaryExpressionNotPlusMinus` includes `PreIncrementExpression` and `PreDecrementExpression`), JLS 4.2 (Primitive Types — `void` is not a type).
- **Expected vs actual:**
  1. Line `41` evaluates `is_punct(toks[k], AT)` before checking `k + 1 < e` and does not require `toks[k + 1].kind == T_IDENT`; after the loop, `first = k` may not be a valid `T_IDENT` (or may equal `e`).
  2. Line `43` checks `has(JV_PRIMS, toks[first].h)` without `toks[first].kind == T_IDENT`, and `JV_PRIMS` includes `void`.
  3. Line `46` calls `past_ann` without verifying `toks[k + 1].kind == T_IDENT`.
  4. Line `55` rejects `(Runnable) @A Foo::m` (starts with `AT`) and `(Object) ++x` (starts with two adjacent `PLUS` tokens; likewise `--x`).
- **Recommended minimal fix:** Adopt `fec9e464`'s `jt_type`-based cast validation, also reject `toks[first].h == hash(b"void")`, and allow adjacent `++`/`--` before an identifier at line `55`.
- **Overlap:** Directly overlaps `fec9e464`.

### M-9: `Q.java_accepts` wrongly rejects `int x = cond ? null : 1;` and returns `UNSURE` for lambda/mref assigned to `void`

- **Function & lines:** `Q.java_accepts` (`engine/sem/java_ex.blood:1007`, `:1013-1020`).
- **Trigger Java snippet:**
  ```java
  void test(boolean cond, Integer i) {
      int x = cond ? null : 1; // valid Java (reference conditional of type Integer, unboxed to int)
      int y = cond ? i : null; // valid Java (same)
  }
  ```
- **JLS citation:** JLS 15.25.3 (Reference Conditional Expressions), JLS 5.2 (Assignment Contexts), JLS 15.27 (Lambda Expressions).
- **Expected vs actual:**
  1. Lines `1013-1020` recursively check both arms of a conditional against `to` directly. When `to` is primitive `int`, the `null` arm calls `java_goes(int, null)` -> `MISFIT` and rejects the entire conditional, even though in Java a `null` arm makes it a reference conditional (`Integer`) that can be unboxed to `int` at assignment (throwing `NullPointerException` at runtime).
  2. Line `1007` checks `java_rank_of(to) < 99`, which does not catch `to.is_b("void")` (`java_rank_of("void") == 99`), returning `UNSURE` instead of `MISFIT` for a lambda/method reference assigned to `void`.
- **Recommended minimal fix:** When `to` is primitive (`java_rank_of(to) < 99`) and either conditional arm has type `null`, check arms against `java_boxed(mut q, to)` (or compute the conditional type via `java_ex` before rejecting). Add `to.is_b("void") ||` at `:1007`.

### M-10: `Q.java_goes_in` diverges from `Q.java_goes_j` for `(Object, TY_TYPE/TY_FUNC)` and `(void, null)`

- **Function & lines:** `Q.java_goes_in` (`engine/sem/java_ex.blood:500`, `:533`) vs `Q.java_goes_j` (`:400`, `:404`).
- **Trigger Java snippet:**
  - `java_goes(Object, TY_TYPE(Foo))` / `java_goes(Object, TY_FUNC(m))` -> `:500` returns `FITS` instead of `UNSURE` (whereas `:532` intends `UNSURE`).
  - `java_goes(void, null)` -> `:533` returns `FITS` (because `java_rank_of("void") == 99`), whereas `java_goes_j(JT_VOID, JT_NULL)` (`:404`) returns `MISFIT`.
- **JLS citation:** JLS 4.10 (Subtyping), JLS 5.2 (Assignment Contexts — `void` is not assignable).
- **Expected vs actual:** `java_goes_j` and `java_goes` should agree on all inputs. `java_goes_in:500` runs before `:532`'s `TY_TYPE`/`TY_FUNC` guard, and `:533` does not exclude `to.is_b("void")`.
- **Recommended minimal fix:** Add `&& from.k != TY_TYPE && from.k != TY_FUNC` at `:500`, and add `if to.is_b("void") { return MISFIT }` before `:533` (and in `:500` check `to.w == 0`).

### M-11: `Q.java_goes_in` omits `S_RECORD` and returns `UNSURE` for bounded non-array `TY_VAR` vs array `to`

- **Function & lines:** `Q.java_goes_in` (`engine/sem/java_ex.blood:504-511`).
- **Trigger Java snippet:**
  ```java
  record R(int x) {}
  interface I {}
  <T extends I> void f(T t) {
      R r = t;        // R is implicitly final, cannot have subtypes implementing I
  }
  <T extends Number> void g(T t) {
      String[] a = t; // Number cannot be an array
  }
  ```
- **JLS citation:** JLS 8.10 (Record Classes are implicitly `final`), JLS 4.10.3 (Array Subtyping).
- **Expected vs actual:** Line `508` checks `S_FINAL == 0` without `S_RECORD`, and line `505` returns `UNSURE` whenever `box.k != TY_INST` (so any array `to` returns `UNSURE` even when `from`'s upper bound is a non-array class or interface other than `Object`/`Cloneable`/`Serializable`).
- **Recommended minimal fix:** Check `(S_FINAL | S_RECORD) == 0` at `:508`, and when `to.is_b("array")`, return `MISFIT` if any bound of `from` is a `TY_INST` other than `Object`/`Cloneable`/`Serializable`.
- **Overlap:** Touches the same block as `badcadc7`.

### M-12: `Q.java_part_at` returns `Object` for `W_SUPER` record args even when the type parameter has a tighter upper bound

- **Function & lines:** `Q.java_part_at` (`engine/sem/java_ex.blood:1177`, `:1180-1191`).
- **Trigger Java snippet:**
  ```java
  record Box<T extends Number>(T value) {}
  void test(Object o) {
      if (o instanceof Box<? super Integer>(var x)) {
          // x has type Number (upper bound of Box.T), NOT Object!
          int n = x.intValue();
      }
  }
  ```
- **JLS citation:** JLS 14.30.1 (Kinds of Patterns — Record Patterns), JLS 5.1.10 (Capture Conversion).
- **Expected vs actual:** Line `1190` unconditionally returns `q.java_lang("Object")` whenever `r.args[p.ptr]` has `w == W_SUPER`, ignoring `p`'s declared upper bound (`Number`). In addition, line `1177` does not skip annotations in qualified record pattern names (`pkg.@A Rec(var x)`), and lines `1180-1186` only infer omitted type arguments when nested inside the exact same record class.
- **Recommended minimal fix:** At `:1190`, resolve `let bs = q.java_bounds(p)` and return `bs[0]` (or intersection of `bs`) instead of hard-coding `Object`.

### M-13: `java_count_tparams` and `java_tparam_names` split on commas inside annotation argument lists

- **Function & lines:** `java_count_tparams` (`engine/sem/java_ex.blood:1032-1042`), `java_tparam_names` (`:1044-1079`).
- **Trigger Java snippet:**
  ```java
  class Outer<@Anno(a = 1, b = 2) T> {
      class Inner {}
  }
  ```
- **JLS citation:** JLS 4.4 (Type Variables), JLS 9.7 (Annotations on Type Parameters).
- **Expected vs actual:** `java_count_tparams` tracks `<` and `>` but not `(` and `)`, so it counts 2 type parameters for `<@Anno(a = 1, b = 2) T>`. `java_tparam_names` skips `(...)` inside the segment loop (`:1058-1065`), *after* line `1051` has already split the segment at `,` with `d == 0`, producing corrupted names for `java_outer_prefix` and `Ty.java_show`.
- **Recommended minimal fix:** Track parenthesis depth (`pd`) alongside angle depth (`d`) in both `java_count_tparams` and `java_tparam_names` (and skip string/char literals inside `@Anno(...)`).

---

## Low Severity Findings

### L-1: `java_op` accepts mismatched `<>=`, `><=`, `<<>=` as assignment operators
- **Function & lines:** `java_op` (`engine/sem/java_ex.blood:25`, `:28`).
- **JLS citation:** JLS 3.12 (Operators), JLS 15.26 (Assignment Operators).
- **Expected vs actual:** Line `25` does not require `h == GT` before matching `pk(">=")`, and line `28` matches `(LT || GT)` with `(pk("<=") || pk(">="))` regardless of direction, accepting `<<>=`, `<>=`, and `><=` as assignment operators (level 1).
- **Recommended minimal fix:** Require matching direction (`h == GT && is_punct(toks[k], pk(">="))` at `:25`, and `h == LT && n.h == pk("<=") || h == GT && n.h == pk(">=")` at `:28`).

### L-2: Conditional/switch same-type fast paths ignore `.w`/`.ptr`; invalid `float & float` and `~double` return numeric types
- **Function & lines:** `Q.java_ex` (`engine/sem/java_ex.blood:267`, `:287`), `Q.java_term` (`:303`), `Q.java_switch_ty` (`:339`, `:362`).
- **JLS citation:** JLS 15.15.5, JLS 15.22.1, JLS 15.25, JLS 15.28.1.
- **Expected vs actual:** Same-type fast paths omit `x.w == y.w` (and `x.ptr == y.ptr`). For invalid `float & float` (levels 5-7) and `~double`, `promoted` returns `float`/`double` rather than `Ty {}`.
- **Recommended minimal fix:** Include `.w == .w` in fast paths; return `Ty {}` for `o.level < 8 && m >= 5` and for `TILDE` with `m >= 5`.

### L-3: `java_term` omits `at == end` adjacency check for postfix `++`/`--`
- **Function & lines:** `Q.java_term` (`engine/sem/java_ex.blood:312`).
- **JLS citation:** JLS 15.14.2 / 15.14.3 (Postfix Increment/Decrement).
- **Expected vs actual:** Unlike `java_operand:93` and `java_term:301`, line `312` does not verify `cx.toks[b - 1].at == cx.toks[b - 2].end`.
- **Recommended minimal fix:** Add `&& cx.toks[b - 1].at == cx.toks[b - 2].end`.

### L-4: `java_into` only filters bare non-final fields; `java_constant` mishandles annotated and non-const `final` locals
- **Function & lines:** `Q.java_into` (`engine/sem/java_ex.blood:219-225`), `Q.java_constant` (`:874`).
- **JLS citation:** JLS 4.12.4, JLS 15.28.
- **Expected vs actual:** `java_into` only checks non-final fields when `b == a + 1`, so `this.f`, `obj.f`, and `f + 1` still yield `INTO_WHO`. `java_constant:874` checks `cx.toks[ty_a - 1].h == JV_FINAL`, which misses `final @Anno int X = 1` (not preceded immediately by `final`) and wrongly accepts `final int x = foo()` or blank finals.
- **Recommended minimal fix:** Walk modifiers past annotations in `java_constant:874` and extend `java_into`'s non-final field check to qualified field accesses.

### L-5: `java_eval_const_int` accepts invalid octal escapes and evaluates `-(-2147483648)` in `i64`
- **Function & lines:** `java_eval_const_int` (`engine/sem/java_ex.blood:891-893`, `:947-955`).
- **JLS citation:** JLS 3.10.6 (Escape Sequences), JLS 15.15.4 (Unary Minus).
- **Expected vs actual:** Lines `947-955` accept octal escapes with `> 3` digits or value `> 255` (`\377`). Line `892` negates in `i64` instead of wrapping 32-bit `int` (`-Integer.MIN_VALUE` stays `Integer.MIN_VALUE`).
- **Recommended minimal fix:** Cap octal escapes to 3 digits and `<= 255`; mask/sign-extend `i64` unary `-` / `~` to `i32` when evaluating `int` constants.

### L-6: `Q.java_casts` returns `UNSURE` instead of `MISFIT` when casting to `void`
- **Function & lines:** `Q.java_casts` (`engine/sem/java_ex.blood:780`).
- **JLS citation:** JLS 5.5 (Casting Contexts).
- **Expected vs actual:** Casting any expression to `void` (`(void) 1`) is always illegal (`MISFIT`), not `UNSURE`.
- **Recommended minimal fix:** Return `MISFIT` unconditionally when `to.is_b("void") || from.is_b("void")`.

### L-7: `Q.java_same` and `Q.java_same_j` lack `q.burn()` / `q.going` guards and return `UNSURE` for raw vs parameterized
- **Function & lines:** `Q.java_same_j` (`engine/sem/java_ex.blood:699-723`), `Q.java_same` (`:726-751`), `Q.java_same_in` (`:763`).
- **JLS citation:** JLS 4.5.1, JLS 4.8.
- **Expected vs actual:** Neither `java_same` nor `java_same_j` calls `q.burn()` or increments/checks `q.going` (only `java_contains` calls `q.burn()`). At `:763`, `a.args.len() != b.args.len()` returns `UNSURE` instead of `MISFIT` for raw `List` vs `List<String>`.
- **Recommended minimal fix:** Add `if q.burn() { return UNSURE }` in `java_same` / `java_same_j` (and optionally return `MISFIT` when one side is raw and the other is parameterized, if callers tolerate it).

### L-8: Miscellaneous edge cases (`same_name`, `java_below`, `Ty.java_show`, `java_outer_prefix`)
- **Function & lines:** `Q.java_below` (`:637`), `Q.same_name` (`:852`), `java_outer_prefix` (`:1103`), `Ty.java_show` (`:1142`).
- **Expected vs actual:**
  - `java_below:637` checks `o.flags & S_FINAL != 0 && o.kind == K_CLASS` without `S_RECORD` (records are implicitly `final`).
  - `same_name:852` stops walking enclosing types after 16 steps and returns `false`.
  - `java_outer_prefix:1103` and `Ty.java_show:1142` render `? extends Self` as `?` whenever `a.r == t.r && a.args.len() == 0`, hiding an explicit upper bound in diagnostics.
- **Recommended minimal fix:** Check `S_FINAL | S_RECORD` at `:637`; keep `a.r == t.r` only if marked as an unbounded wildcard (`a.ptr == 1`).

### L-9: Duplicated logic and sticky `q.cut` on intersection `FITS`
- **Function & lines:** `java_ops` (`:124-131`) vs `java_else` (`:157-164`); `Q.java_below` (`:597-605`) vs (`:618-625`); `Q.java_goes_in` (`:482-487`).
- **Expected vs actual:** `java_ops` duplicates `java_else` inline; `java_below` duplicates the wildcard-bound check inline. In `java_goes_in:482-487`, if part 1 of an intersection cuts (`q.cut = true`, `UNSURE`) and part 2 returns `FITS`, `q.cut` remains `true` and causes the outer memo entry for `FITS` to carry a conservative depth tag (sound, slightly reduces cache hits).
- **Recommended minimal fix:** Reuse `java_else` in `java_ops` and extract a small helper in `java_below`; optionally save/restore `q.cut` on certain `FITS` returns in `java_goes_in`.
