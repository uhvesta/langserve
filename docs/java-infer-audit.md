# Audit of `engine/sem/java_infer.blood` (JLS Ch. 18 Type Inference)

Static audit of `engine/sem/java_infer.blood` (base `6bcdb06d`) against JLS §18.2–18.5, §15.9.3, §15.12.2.6, §15.13, §15.25, §15.27, §15.28.1, §5.1.10, §4.5.1, §4.10.4, and §9.9. No files outside this document were edited, and no compiler/test commands were executed.

## Summary of Verified Bugs

| ID | Sev | Area | Location | Issue |
| --- | --- | --- | --- | --- |
| B1 | High | Reduction (§18.2.3/§18.2.4) | `engine/sem/java_infer.blood:195-198`, `252` | Ground subtype and equality constraints skip compatibility checks; `inf_equal` also skips `INF_C` |
| B2 | High | Waiting / Poly Lambdas (§18.5.2.2) | `engine/sem/java_infer.blood:1065` | Deferred lambda/method-ref whose target is an unresolved `INF_V` aborts with `s.no(54)` |
| B3 | High | Capture / Reduction (§18.2.3, §18.4) | `engine/sem/java_infer.blood:216`, `429-440` | `inf_below` captures inside recursive calls; `inf_glb` rejects distinct lower-bounded `INF_C`s and lacks intersection construction |
| B4 | High | Unchecked Fallback (§18.5.2.1, §15.12.2.6) | `engine/sem/java_infer.blood:880-891` | Resolves `T` instead of erasing declared return type; misses `s.raw` from `s.wait`; erases unsubstituted member return; rejects diamond `<>` |
| B5 | High | Resolution Ordering (§18.4) | `engine/sem/java_infer.blood:355-368` | Resolves a variable in an SCC while ignoring unresolved `INF_V` lower/upper bounds in the same set |
| B6 | High | `throws` Bounds (§18.2.5, §18.4) | `engine/sem/java_infer.blood:365`, `270`, `1134-1140`, `1304` | Forces `RuntimeException` even for stricter upper bounds; drops `thrown` across `eq`; ignores proper `throws` coverage; `inf_mref` skips `throws` when `quiet` |
| B7 | Med | Wildcard Capture (§5.1.10) | `engine/sem/java_infer.blood:120-136` | Multi-bound type params fail or drop `b[1..]`; incomparable bounds fail instead of intersecting; `inf_has(p, INF_V)` drops declared bound; erased compare picks weaker supertype |
| B8 | Med | Incorporation (§18.3.1) | `engine/sem/java_infer.blood:302-307` | Pairwise upper-bound incorporation misses common supertypes when neither type is a subtype of the other, and skips `INF_C`/`TY_VAR` |
| B9 | Med | Resolution Cycles (§18.4) | `engine/sem/java_infer.blood:370-394` | Mutual F-bound cycles (`set.len() > 1`) fail with `s.no(25)`; single-var cycles reject non-`TY_INST` upper bounds |
| B10 | Med | Array Subtyping (§18.2.3) | `engine/sem/java_infer.blood:207-211` | Accepts `T[] <: NonArrayInst` for any `TY_INST` (not just `Object`/`Cloneable`/`Serializable`); rejects `TVar <: U[]` before checking bounds |
| B11 | Med | Intersection Functional Targets (§9.9, §18.2.1) | `engine/sem/java_infer.blood:914-916`, `986-987`, `1098` | `inf_ground` rejects intersection target types (`&`) with `s.no(45)` |
| B12 | Med | Primitive/Boxing Fallback (§18.5.2.1) | `engine/sem/java_infer.blood:953-960` | Primitive return target checks only direct `eq`/`low`, ignores transitive `INF_V` lower bounds and `up` bounds, and never checks unboxing compatibility |
| B13 | Med | Containment Reduction (§18.2.3) | `engine/sem/java_infer.blood:236` | `⟨? super S' <= ? extends α⟩` fails with `s.no(15)` instead of reducing to `⟨Object = α⟩` |
| B14 | Med | Lambda Param Typing (§18.5.3, §15.27.1) | `engine/sem/java_infer.blood:1023-1027`, `1110-1118` (with `engine/sem/java.blood:3070-3073`) | `java_typed_lambda` misclassifies `(@Ann T x)` and `(final var x)`; `inf_lambda` only matches direct `TY_VAR` params and overwrites repeated type params |
| B15 | Med | `inf_below` Multi-Bound Bailout (§18.2.3) | `engine/sem/java_infer.blood:213-214` | Early `return` on the first non-`INF_V` `TY_VAR` bound skips remaining intersection bounds |
| B16 | Med | `switch` Targeting & `ja_number_cond` (§15.25, §15.28.1) | `engine/sem/java_infer.blood:765-796`, `1588`, `1812` | `ja_number_cond` treats mixed boolean/numeric and prim/`null` conditionals as standalone; `ja_open_result` and `ja_sam_of` do not traverse `switch` expressions |
| B17 | Med | Record Constructor Mref (§15.13.1, §8.10.4) | `engine/sem/java_infer.blood:1314` | `inf_mref` uses `[]` instead of `q.ja_params(m)` for implicit generic record constructors |
| B18 | Low | `inf_waiting` Output Vars (§18.5.2.2) | `engine/sem/java_infer.blood:1070-1084` | Collects output vars from all of `to` instead of return/throws; resolves inputs sequentially instead of together |
| B19 | Low | Early Resolution in `inf_gives` (§18.5.2.1) | `engine/sem/java_infer.blood:962-978` | Resolves `g` before `s.wait` and remaining args; only checks top-level `to.args` for wildcards |
| B20 | Low | `ja_infer` Capture Error & `inf_mref` `getClass` (§4.3.2) | `engine/sem/java_infer.blood:1646`, `1379-1386` | `ja_infer` ignores `s.bad` after `inf_capture` on `s.gives`; unbound `C::getClass` uses `on` instead of receiver param `ps[0]` |
| B21 | Low | `inf_eq` Equality Bound Propagation (§18.3.1) | `engine/sem/java_infer.blood:270-279` | When adding `α_i = α_j`, `s.vars[j].eq` is not propagated to `α_i` (also skips `thrown` propagation, see B6) |
| B22 | Low | `inf_show_in` Cycle & Wildcarded `INF_C` | `engine/sem/java_infer.blood:162`, `167`, `174-179` | `seen.contains(a.ptr)` fails to short-circuit when `c.low.known()`; `? extends CAP` / `? super CAP` drops to `Ty {}`; `show_fun` turns top-level lower-bounded `CAP` into `c.up` |
| B23 | Low | Explicit `new <A>C<B>(...)` & `ja_root` (§15.9.3) | `engine/sem/java_infer.blood:847`, `1511` | `written` is always `false` for `J_NEW`; `ja_root` returns `NONE` for non-diamond `new` calling a generic constructor |

---

## Verified Bugs

### B1. Ground subtype/equality constraints skip checking; `inf_equal` ignores `INF_C`
- **Location**: `engine/sem/java_infer.blood:195-198` (`inf_below`), `engine/sem/java_infer.blood:252` (`inf_equal`).
- **JLS**: §18.2.3 (proper `⟨S <: T⟩` reduces to `true` iff `S <: T`), §18.2.4 (proper `⟨S = T⟩` reduces to `true` iff `S` is the same type as `T`; capture vars are distinct from other types).
- **Repro**:
  ```java
  static <T extends Number> T f(T x) { return x; }
  void test() { f("hi"); } // incorporation produces ⟨String <: Number⟩
  static <T> void same(List<T> a, List<T> b) {}
  void test2(List<?> a, List<?> b) { same(a, b); } // ⟨CAP#0 = CAP#1⟩
  ```
- **Expected vs actual**: Both must fail reduction (`s.no(...)`). Actual: `inf_below` returns unconditionally when neither side has `INF_V`/`INF_C` (only checking rawness), and `inf_equal` returns unconditionally whenever neither side has `INF_V` — silently accepting `String <: Number`, `Integer = Long`, and `CAP#0 = CAP#1`.
- **Minimal fix**: In `inf_below` lines 195-198, check `q.java_goes(to, t)` (accept `FITS` or raw supertype with `s.raw = true`; fail on `MISFIT`). In `inf_equal` line 252, check `!inf_has(a, INF_C) && !inf_has(b, INF_C)` too, fail when either has `INF_C` (since `inf_same` already ran at line 249), and verify `q.java_same(a, b) == FITS` for proper types.

### B2. `inf_waiting` aborts when a lambda/mref target is an unresolved inference variable
- **Location**: `engine/sem/java_infer.blood:1065` (`inf_waiting`), called from `ja_infer:1637` before `inf_resolve:1638`.
- **JLS**: §18.5.2.2 (resolution of input variables before reducing deferred lambda/mref constraints).
- **Repro**:
  ```java
  static <T> T id(T x) { return x; }
  static <T> T pick(T a, T b) { return a; }
  void test(Function<String, Integer> g) {
      Function<String, String> f = id(x -> x);
      Function<String, Integer> h = pick(s -> s.length(), g);
  }
  ```
- **Expected vs actual**: `α` has upper bound `Function<String, String>` (or lower bound `Function<String, Integer>`) and should resolve to that functional interface before reducing the lambda. Actual: `s.now(w.to)` is still `INF_V` and line 1065 aborts with `s.no(54)`.
- **Minimal fix**: When `to` is `INF_V`, treat it as an input variable of the waiting item (or call `q.inf_resolve(mut s, to.ptr.to_u64())` when no other waiting item outputs `to`), then re-read `s.now(w.to)` before `inf_ground`.

### B3. Recursive capture in `inf_below` leaks `INF_C` into bounds; `inf_glb` fails on `INF_C` and intersections
- **Location**: `engine/sem/java_infer.blood:216` (`inf_below`), `engine/sem/java_infer.blood:429-440` (`inf_glb`), `engine/sem/java_infer.blood:412-415` (`inf_lub`).
- **JLS**: §18.2.3 (capture conversion is NOT applied recursively inside subtype constraints), §18.4 (`glb(U_1, ..., U_k)` is the intersection when no bound is least).
- **Repro**:
  ```java
  static <T> T meet(List<? super T> a, List<? super T> b) { return null; }
  void test(List<? super Integer> a, List<? super Number> b) {
      Integer x = meet(a, b);
  }
  static <T extends Closeable & Flushable> void both() {}
  static <T> void nested(Box<? extends List<T>> x) {}
  void test2(Box<List<? extends String>> b) { nested(b); } // should be rejected
  ```
- **Expected vs actual**:
  1. `meet(a, b)`: `⟨? super Integer <= ? super α⟩` and `⟨? super Number <= ? super α⟩` reduce without capture to `α <: Integer` and `α <: Number`, so `T = Integer`. Actual: line 216 captures both to `CAP#0`/`CAP#1` (`α <: CAP#0`, `α <: CAP#1`); `inf_glb` unwraps `x0` to `low` (`Number`) but not `t`, and line 435 rejects `inf_has(t, INF_C)`, returning `Ty {}` (`s.no(24)`). (Same `inf_has(t, INF_C)` rejection affects `inf_lub` line 415 for two lower-bounded `INF_C`s.)
  2. `both()`: `inf_glb([Closeable, Flushable])` returns `Ty {}` (`s.no(24)`) instead of `Closeable & Flushable`.
  3. `nested(b)`: line 216 captures nested `List<? extends String>` into `List<CAP#0>` and binds `α = CAP#0`, instead of reducing `⟨? extends String <= α⟩` to failure.
- **Minimal fix**: Move `inf_capture` out of `inf_below` to top-level expression boundaries (`inf_arg` / `inf_gives`). In `inf_glb`, unwrap lower bounds of both `t` and `x0`, and when no single bound is least, sort with `java_parts_order` and return `Ty.of("&", ...)` (after filtering `Object` and supertypes).

### B4. Unchecked conversion erasure fallback violates §18.5.2.1 / §15.12.2.6
- **Location**: `engine/sem/java_infer.blood:880-891` (`inf_call`).
- **JLS**: §18.5.2.1, §15.12.2.6 (if unchecked conversion was necessary, return type is the erasure of the member's declared return type, substituted with receiver args — not the inferred `T`).
- **Repro**:
  ```java
  static <T> T first(List<T> xs, T fallback) { return fallback; }
  void test(List raw) {
      String s = first(raw, "b"); // compile error: result is Object, not String
  }
  static <T> T run(Supplier<List<T>> f, T fallback) { return fallback; }
  void test2(List raw) {
      String s = run(() -> raw, "b"); // s.raw set later in inf_waiting
  }
  class Box<E> { E m(List<String> xs) { return null; } }
  void test3(Box<String> b, List raw) {
      String s = b.m(raw); // member return is String, not E -> Object
  }
  ```
- **Expected vs actual**:
  1. Lines 884-887 resolve `gives` (`α`) from `"b"` to `String`, returning `String` instead of `|T| = Object` (and contradicting `first(raw, List.of("b"))`, where `α` was already set to `String` so line 884 falls into the `else` branch and returns `Object`).
  2. Line 892 restores `s.raw = had` before `inf_waiting` (line 1637) executes deferred lambdas/mrefs, so `s.raw` set inside a deferred lambda never erases its call's return type.
  3. Line 888 erases unsubstituted `q.java_sig(h.r)` (`E` → `Object`) rather than `java_subst(g, own, given)` (`String`).
  4. Line 882 rejects `s.raw` on `n.k == J_NEW` (diamond) with `s.no(102)`.
- **Minimal fix**: Always erase `java_subst(g, own, given)` (never resolve `gives` first). Track unchecked conversion per call ID (e.g. a map/flag on `JInf` or stack pushed onto `IWait`) so deferred lambdas/mrefs can mark their enclosing call raw and re-run erasure before `inf_resolve`. Handle diamond `J_NEW` per §15.9.3/§18.5.2 instead of failing with `s.no(102)`.

### B5. `inf_resolve` resolves variables in an SCC before resolving their `INF_V` bounds
- **Location**: `engine/sem/java_infer.blood:355-368` (`inf_resolve`).
- **JLS**: §18.4 (all variables in the minimal unresolved subset `{α_1, ..., α_n}` are resolved together from the proper lower bounds of the set, or upper bounds if none have proper lower bounds).
- **Repro**:
  ```java
  // Cycle / chain in the same minimal set:
  // α has low = [Integer, β], β has low = [Double], up = [α]
  // α has smaller index than β -> how=0 picks α with ts=[Integer], ignoring β!
  ```
- **Expected vs actual**:
  - In `how == 0` (line 361), an `x` in `v.low` that is `TY_VAR` (`INF_V`) is ignored while `whole` stays `true`. If `α` has both a proper lower bound `Integer` and an inference-variable lower bound `β` (with `β :> Double`), `α` is prematurely resolved to `Integer` instead of `lub(Integer, Double)`.
  - In `how == 1` (lines 361-362), `α` with `v.low = [β]` and `v.up = [Object]` still passes `whole = true` and resolves to `Object` before `β`'s own lower bounds are processed (e.g. `β :> List<γ>` where `γ = String`). Similarly, `v.up = [Number, β]` ignores `β`.
- **Minimal fix**: Collect proper lower bounds only from variables in `set` that have no unresolved `INF_V` in `low` (or resolve all variables in `set` simultaneously per §18.4 by forming `T_i = lub(proper lower bounds of α_i)` once all dependencies are accounted for, falling back to `how == 1` only when no variable in `set` has proper lower bounds).

### B6. `throws` inference variable bounds violate §18.2.5 and §18.4
- **Location**: `engine/sem/java_infer.blood:365` (`inf_resolve`), `270-279` (`inf_eq`), `1134-1140` (`inf_lambda`), `1304` & `1370-1375` (`inf_mref`).
- **JLS**: §18.2.5 (filter checked exceptions already covered by proper `throws` types), §18.4 (`throws α` resolves to `RuntimeException` only if proper upper bounds of `α` are at most `Exception`, `Throwable`, and `Object`).
- **Repro**:
  ```java
  interface ThrowingFn<E extends Exception> { void run() throws IOException, E; }
  static <E extends Exception> void exec(ThrowingFn<E> fn) throws E {}
  void test1() { exec(() -> { throw new IOException(); }); } // E should be RuntimeException

  interface IOOnly<E extends IOException> { void run() throws E; }
  static <E extends IOException> void execIO(IOOnly<E> fn) throws E {}
  void test2() throws IOException { execIO(() -> {}); } // E should be IOException, not RuntimeException
  ```
- **Expected vs actual**:
  1. Line 365 unconditionally resolves any `v.thrown` variable without proper lower bounds to `RuntimeException`, even when `v.up = [IOException]` (`test2`).
  2. `inf_eq` (lines 270-279) does not propagate `thrown` between equated variables `α_i = α_j`, so resolving `α_j` first resolves it to `Exception` instead of `RuntimeException`.
  3. `inf_lambda` (line 1140) and `inf_mref` (line 1374) add every checked exception to every `INF_V` in `throws` without skipping exceptions already covered by proper types in the SAM's `throws` clause (`test1`).
  4. `inf_mref` (line 1304) returns early when `quiet` is `true` (e.g. `void` SAM return) on an inexact method reference, skipping lines 1370-1375 completely.
- **Minimal fix**: In `inf_resolve` line 365, choose `RuntimeException` only when every proper upper bound in `ts` is `Exception`, `Throwable`, or `Object` (and propagate `thrown` across `α_i = α_j` in `inf_eq`). In `inf_thrown`, return proper `throws` types alongside `INF_V`s and skip `x` in `inf_lambda`/`inf_mref` if `java_goes(proper, x) == FITS`. In `inf_mref` line 1304, do not skip the hit/throws check when `may.len() > 0`.

### B7. `inf_capture` mishandles multi-bounds, incomparable bounds, `INF_V`, and parameterized bounds
- **Location**: `engine/sem/java_infer.blood:120-136` (`inf_capture`).
- **JLS**: §5.1.10 (upper bound of capture of `? extends U` is `glb(U, B_i[...])`; for `?` / `? super U` it is `B_i[...]`, including intersections when `b.len() > 1`).
- **Repro**:
  ```java
  class Multi<T extends Serializable & Comparable<T>> { T get() { return null; } }
  void test1(Multi<?> m) { m.get(); } // b.len() == 2 -> declared is Ty {} -> s.no(5)

  class NumBox<T extends Number> { T get() { return null; } }
  void test2(NumBox<? extends Comparable<?>> b) { b.get(); } // incomparable -> s.no(3)

  class ListBox<T extends List<Number>> { T get() { return null; } }
  void test3(ListBox<? extends List<?>> b) { b.get(); } // erased compare picks List<?>
  ```
- **Expected vs actual**:
  1. Line 121 sets `declared = Ty {}` when `b.len() > 1`, so `Multi<?>` and `Multi<? super X>` fail with `s.no(5)`, while `Multi<? extends String>` drops `b[1..]`. Line 120 also sets `obj = true` whenever `b[0]` is `Object`, even if `b.len() > 1` (e.g. `Object & Runnable`).
  2. Lines 130-133 call `s.no(3)` when neither erased bound is a subtype of the other instead of forming the intersection `glb(p, declared)`.
  3. Line 131 (`if inf_has(p, INF_V)`) unconditionally drops `declared`, losing `T`'s declared upper bound when capturing `Box<? extends α>`.
  4. Line 130 compares **erased** types `java_erased(p)` and `java_erased(b[0])`, so `ListBox<? extends List<?>>` picks the weaker `List<?>` instead of `List<Number>`.
- **Minimal fix**: Build `declared` as `Ty.of("&", subst_bs)` when `b.len() > 1` and require `b.len() == 1` for `obj`. When `p` and `declared` are not subtypes (using `java_goes(declared, p)` / `java_goes(p, declared)`, not erased types) or `inf_has(p, INF_V)`, form the intersection `p & declared` (or keep both bounds) instead of dropping `declared` or aborting.

### B8. Pairwise upper-bound incorporation misses common supertypes
- **Location**: `engine/sem/java_infer.blood:302-307` (`inf_up`).
- **JLS**: §18.3.1 (for `α <: S` and `α <: T`, if `S` and `T` share **any** supertype `G` with `G<A_1,...,A_n>` and `G<B_1,...,B_n>`, incorporate `⟨A_k = B_k⟩` for non-wildcard `k`).
- **Repro**:
  ```java
  interface I1 extends List<String> {}
  interface I2<X> extends List<X> {}
  static <T extends I1, U> void f(T a) {} // α <: I1 and α <: I2<β> -> β = String
  ```
- **Expected vs actual**: `java_as(I1, I2)` and `java_as(I2, I1)` are both `.None`, so `⟨String = β⟩` is never emitted. Also line 303 skips `x`/`t` when either is `INF_C` (capture var) or `TY_VAR` instead of inspecting its upper bounds.
- **Minimal fix**: Walk the common supertype refs shared by `q.java_line(x.r).kin_r ∪ {x.r}` and `q.java_line(t.r).kin_r ∪ {t.r}` (unwrapping `INF_C.up` / `TY_VAR` bounds) and equate matching non-wildcard type arguments.

### B9. `inf_resolve` rejects mutual F-bound cycles (`set.len() > 1`)
- **Location**: `engine/sem/java_infer.blood:370-394` (`inf_resolve`).
- **JLS**: §18.4 (when a minimal dependency set `{α_1, ..., α_n}` has no proper lower bounds, introduce fresh type variables `Z_1, ..., Z_n` simultaneously for all variables in the set).
- **Repro**:
  ```java
  interface Node<N extends Node<N, E>, E extends Edge<N, E>> {}
  interface Edge<N extends Node<N, E>, E extends Edge<N, E>> {}
  static <N extends Node<N, E>, E extends Edge<N, E>> void walk() {}
  void test() { walk(); }
  ```
- **Expected vs actual**: Line 370 requires `set.len() == 1`, so any mutual F-bound hits line 394 `s.no(25)`. Line 377 also rejects non-`TY_INST` upper bounds (e.g. a declared `TY_VAR` in an intersection bound) with `s.no(26)` (note: error code `26` is also reused at line 820).
- **Minimal fix**: Generalize lines 370-392 to allocate one fresh `ICap` per variable in `set` when none have `low`/`eq`/`thrown`, substitute all of `set` simultaneously into every `ups` list, and call `inf_set` for each.

### B10. Array subtyping accepts unrelated `TY_INST` targets and rejects `TY_VAR <: U[]`
- **Location**: `engine/sem/java_infer.blood:207-211` (`inf_below`).
- **JLS**: §18.2.3, §4.10.3 (an array type is only a subtype of `Object`, `Cloneable`, `Serializable`, or another array type; when `S` is a type variable or intersection and `T` is an array type, reduce against `S`'s upper bounds).
- **Repro**:
  ```java
  static <T> void bad(T[] a, List<T> b) {}
  // When reducing ⟨String[] <: List<α>⟩, line 208 silently returns OK!
  static <T extends String[], U> void arrBound(T t, U[] u) {}
  // When reducing ⟨T <: α[]⟩, line 211 fails with s.no(10) before checking T's bound!
  ```
- **Expected vs actual**: Line 208 accepts any `to.k == TY_INST` without checking `Object`, `Cloneable`, or `Serializable`. Line 211 rejects any `to.k != TY_INST` before checking `t`'s upper bounds (`t.k == TY_VAR` or `t.is_b("&")`).
- **Minimal fix**: In line 208, fail with `s.no(9)` unless `to` is `Object`, `Cloneable`, or `Serializable` (or a matching reference array). Move the `t.k == TY_VAR` / `t.is_b("&")` bound expansion above line 211.

### B11. `inf_ground` rejects intersection functional interface targets
- **Location**: `engine/sem/java_infer.blood:914-916` (`inf_arg`), `986-987` (`inf_ground`), `1098` (`inf_lambda`).
- **JLS**: §9.9 (function type of an intersection type), §18.2.1.
- **Repro**:
  ```java
  static <F extends Function<String, Integer> & Serializable> F make(F f) { return f; }
  void test() { make(s -> s.length()); }
  ```
- **Expected vs actual**: `java_sam` (`engine/sem/java.blood:3575`) and `ja_ground_typed` (`engine/sem/java_infer.blood:1770`) both support `&`, but `inf_ground` line 987 aborts with `s.no(45)` when `t.k != TY_INST` (and `inf_lambda` line 1098 calls `q.java_self(to.r)` unconditionally).
- **Minimal fix**: Handle `t.is_b("&")` in `inf_ground` by grounding each `TY_INST` member (and selecting the single member with `java_sam` in `inf_lambda` line 1098).

### B12. Primitive target handling in `inf_gives` misses transitive `INF_V` and `up` bounds
- **Location**: `engine/sem/java_infer.blood:953-960` (`inf_gives`).
- **JLS**: §18.5.2.1 (if target `T` is primitive and return type is `α`, resolve `α` against `B_2` if constrained by proper bounds; otherwise add `⟨α = box(T)⟩`).
- **Repro**:
  ```java
  static <T> T id(T x) { return x; }
  void test1() { double d = id(id(1)); } // outer α.low = [β], not Integer
  static <T extends Integer> T make() { return null; }
  void test2() { long l = make(); } // α.up = [Integer], α.low = []
  void test3() { int i = id(1L); } // Long cannot unbox+widen to int
  ```
- **Expected vs actual**:
  1. `test1`: outer `α.low` is `[β]`; `java_rank_of(java_unboxed(β))` is `99`, so line 958 forces `α = Long`/`Double` instead of resolving `β` → `Integer`.
  2. `test2`: line 958 ignores `α.up = [Integer]` and forces `α = Long` (contradicting `α <: Integer`, masked by B1).
  3. `test3`: line 957 resolves `α = Long` and returns without checking that `Long` can unbox and widen to `int`.
- **Minimal fix**: Check reachability to a proper unboxable lower/eq/up bound (not only direct entries of `v.eq`/`v.low`), resolve `g` in those cases, and verify `q.java_goes(to, s.now(g)) == FITS`.

### B13. Containment `⟨? super S' <= ? extends α⟩` rejected instead of `⟨Object = α⟩`
- **Location**: `engine/sem/java_infer.blood:236` (`inf_within`).
- **JLS**: §18.2.3 (containment constraint for `? super S' <= ? extends T` reduces to `⟨Object = T⟩`).
- **Repro**:
  ```java
  static <T> void match(List<? extends T> x) {}
  void test(List<? super String> xs) { match(xs); } // when not captured to Object first
  ```
- **Expected vs actual**: Line 236 calls `s.no(15)` whenever `a.w == W_SUPER` and `b.w == W_EXTENDS` (unless `b` is already literally `?` or `? extends Object`). Should reduce to `⟨Object = java_plain(b)⟩`.
- **Minimal fix**: Replace line 236 with `q.inf_equal(mut s, q.java_lang("Object"), java_plain(b)); return`.

### B14. Explicitly typed lambda detection and wildcard parameterization (§18.5.3)
- **Location**: `engine/sem/java_infer.blood:1023-1027` (`ja_untyped`), `1110-1118` (`inf_lambda`), plus helper `engine/sem/java.blood:3070-3073` (`java_typed_lambda`).
- **JLS**: §15.27.1 (parameter modifiers/annotations and `var`), §18.5.3 (explicitly typed lambda refines target functional interface using `⟨written[i] = F_i⟩`).
- **Repro**:
  ```java
  void test1() { f((@Nullable String s) -> s.length()); } // treated as untyped
  void test2() { f((final var x) -> x.length()); } // treated as explicitly typed
  interface MyBi<T> extends BiConsumer<T, T> {}
  void test3() { g((MyBi<? super String>) (String a, Object b) -> {}); } // overwrites f.args[0]
  ```
- **Expected vs actual**:
  1. `java_typed_lambda` checks `toks[a + 1].kind == T_IDENT`, so `(@Nullable String s)` returns `false` (untyped); `ja_untyped` checks `toks[at + 1].h == JV_VAR`, so `(final var x)` is treated as explicitly typed.
  2. Line 1112 only refines when `ps[i]` is directly a `TY_VAR` (missing `interface MyFn<X> extends Function<List<X>, String>`), and overwrites `f.args[v.ptr]` in place without checking repeated occurrences (`BiConsumer<T, T>`).
- **Minimal fix**: Skip leading annotations and `final` when classifying `java_typed_lambda` / `ja_untyped`. In `inf_lambda` lines 1110-1118, allocate fresh `INF_V`s for wildcard slots in `to.args` and reduce `⟨written[i] = F_i⟩` and `⟨f.args[k] <= to.args[k]⟩` per §18.5.3.

### B15. Early `return` on first `TY_VAR` bound in `inf_below`
- **Location**: `engine/sem/java_infer.blood:213-214` (`inf_below`).
- **JLS**: §18.2.3 (an intersection type `T_1 & ... & T_n` is a subtype of `U` if **any** `T_i` is a subtype of `U`).
- **Repro**:
  ```java
  static <T, U extends T & List<String>> void f(U u) { take(u); }
  static <X> void take(List<X> xs) {}
  ```
- **Expected vs actual**: `all` is `[T, List<String>]`. On `i = 0`, `x` is `T` (`TY_VAR`, `r != INF_V`); line 214 calls `inf_below(mut s, T, List<α>)` (which sets `s.bad = true` via `s.no(12)`) and immediately returns, never trying `List<String>`.
- **Minimal fix**: Speculate on `x` (save/restore `s.bad` / `s.why` or check `java_as` on all bounds before committing), only failing with `s.no(12)` if no bound in `all` succeeds.

### B16. `ja_number_cond` over-classifies standalone conditionals; `switch` missing in two upward walks
- **Location**: `engine/sem/java_infer.blood:765-796` (`ja_number_cond`), `1588` (`ja_open_result`), `1812` (`ja_sam_of`).
- **JLS**: §15.25.2 (only all-numeric or all-boolean conditionals are standalone; `cond ? true : 1`, `cond ? 1 : null`, and `cond ? true : null` are reference/poly conditionals), §15.28.1.
- **Repro**:
  ```java
  void test1(boolean c) { Byte b = c ? 1 : null; } // poly, not standalone Integer
  void test2(boolean c) { Object o = c ? true : 1; } // reference conditional
  void test3(int k) { call(switch (k) { case 1 -> () -> List.of(); default -> () -> List.of("a"); }); }
  ```
- **Expected vs actual**:
  1. `ja_number_cond` collapses both numeric (`rank 1..6`) and boolean (`rank 0`) into `JS_PRIM` and ignores `JS_NULL` as long as `nulls < arms.len()`, so `c ? true : 1`, `c ? 1 : null`, and `c ? true : null` all return `Some(true)` (standalone).
  2. `ja_open_result` (line 1588) and `ja_sam_of` (line 1812) walk past `J_PAREN` and `J_COND` only, missing `J_EXPR`/`J_CASE`/`J_YIELD`/`J_SWITCH` arms (unlike `ja_root` lines 1521-1532 and `ja_put_into` → `ja_wanted`).
- **Minimal fix**: In `ja_number_cond`, return `Some(false)` on any `JS_NULL` arm or mix of boolean and numeric ranks. Extract a shared upward-walker helper (matching `ja_root` lines 1519-1532) for `ja_open_result` and `ja_sam_of`.

### B17. `inf_mref` omits implicit record canonical constructor parameters
- **Location**: `engine/sem/java_infer.blood:1314` (`inf_mref`).
- **JLS**: §15.13.1, §8.10.4.
- **Repro**:
  ```java
  record Pair<A, B>(A first, B second) {}
  BiFunction<String, Integer, Pair<String, Integer>> f = Pair::new;
  ```
- **Expected vs actual**: `inf_call` line 833 calls `q.ja_params(h.r)` to obtain implicit record component types; `inf_mref` line 1314 sets `us = []` when `bare` is `true`, so `many != us.len()` fails with `s.no(75)`.
- **Minimal fix**: Use `q.ja_params(m)` in `inf_mref` line 1314.

### B18. `inf_waiting` output variable set and sequential input resolution
- **Location**: `engine/sem/java_infer.blood:1070-1084` (`inf_waiting`).
- **JLS**: §18.5.2.2 (output variables come from the function return type `R`, not all of `to`; input variables are resolved simultaneously).
- **Expected vs actual**: Line 1072 calls `inf_vars(to, mut all)` instead of `inf_vars(g, mut all)` (plus `throws` vars), creating spurious dependencies on parameter-only variables of explicitly-typed lambdas or non-functional positions. Line 1084 resolves `ins[pick]` one variable at a time instead of together, and line 1083 fails with `s.no(55)` on cyclic deferred dependencies instead of picking the smallest dependency-closed subset.
- **Minimal fix**: Extract `g` from `inf_fun` (line 1068) to compute `outs`, and pass the full `ins[pick]` set to a simultaneous resolver.

### B19. Early resolution in `inf_gives` runs before `s.wait` and remaining args
- **Location**: `engine/sem/java_infer.blood:962-978` (`inf_gives`).
- **JLS**: §18.5.2.1 (capture-triggering early resolution runs after `B_2` and `C` when resolving the outer call, not mid-argument-list).
- **Expected vs actual**: Line 972 resolves `g` immediately whenever `to` has no top-level wildcards and `g.eq`/`g.low` has any wildcard arg — before remaining arguments or `s.wait` lambdas contribute bounds. Line 964 also checks only top-level `to.args` for `w != 0`, missing nested wildcards such as `Map<String, List<?>>`.
- **Minimal fix**: Defer wildcard-triggered resolution to `inf_resolve` (or run it only after `s.wait` is drained), and recurse into `to.args` when checking for wildcards.

### B20. Unchecked `s.bad` after `inf_capture` in `ja_infer`; `C::getClass` uses qualifier instead of `ps[0]`
- **Location**: `engine/sem/java_infer.blood:1646` (`ja_infer`), `engine/sem/java_infer.blood:1379-1386` (`inf_mref`).
- **JLS**: §4.3.2 (`getClass()` returns `Class<? extends |T|>` where `T` is the static receiver type).
- **Expected vs actual**:
  1. Line 1646 calls `q.inf_capture(mut s, t)` without checking `s.bad`, silently storing `Ty {}` in `a.inf.gives` if capture fails.
  2. For unbound `Object::getClass` targeted at `Function<String, Class<? extends String>>`, line 1381 erases `on.instance()` (`Object`) instead of `ps[0]` (`String`).
- **Minimal fix**: Guard line 1646 with `if !s.bad` (or fall back to `s.show(s.now(x.1), 0)`). In line 1381, use `s.now(ps[0])` when `is_type` is `true`.

### B21. `inf_eq` skips propagating `s.vars[j].eq` on `α_i = α_j`
- **Location**: `engine/sem/java_infer.blood:270-279` (`inf_eq`).
- **JLS**: §18.3.1 (symmetry/transitivity of equality bounds).
- **Expected vs actual**: Line 270 appends `α_i` directly to `s.vars[j].eq` without invoking `inf_eq`, and lines 276-278 propagate `jl` and `ju` but not `s.vars[j].eq`. Non-proper equality bounds already on `α_j` are not immediately incorporated against `α_i`'s bounds (only later if substitution triggers them).
- **Minimal fix**: Clone `s.vars[j].eq` alongside `jl`/`ju` and call `q.inf_equal(mut s, x, inf_var(i))` for each existing entry (excluding `α_i`).

### B22. `show_in` cycle guard on lower-bounded `INF_C` and `show_fun` projection
- **Location**: `engine/sem/java_infer.blood:162`, `167`, `174-179` (`JInf.show_in`, `JInf.show_fun`).
- **Expected vs actual**: Line 162 only short-circuits `seen.contains(a.ptr)` when `!c.low.known()`; a cycle through a lower-bounded capture recurses to `depth > 12` and returns `Ty {}`. Line 167 returns `Ty {}` whenever a capture appears under a wildcard (`? extends CAP#0`). `show_fun` calls `s.show(a, 0)`, which projects a top-level lower-bounded `CAP` to `c.up` (`Object`), discarding `c.low`.
- **Minimal fix**: Handle `seen.contains(a.ptr)` for lower-bounded captures (e.g. emit `s.any`), project `c.low` when `c.low.known()` in `show_fun` if appropriate for contravariant positions, and preserve `a.w` when `u.w == 0` on line 167.

### B23. Explicit constructor type args ignored on `J_NEW`; `ja_root` skips generic constructors on non-diamond `new`
- **Location**: `engine/sem/java_infer.blood:847` (`inf_call`), `1511` (`ja_root`).
- **JLS**: §15.9.3.
- **Expected vs actual**: Line 847 sets `written = n.k == J_CALL && ...`, ignoring explicit `<A>` in `new <A>Box<B>(x)`. Line 1511 returns `NONE` for any non-diamond `J_NEW`, preventing `ja_infer`/`ja_bound` on `new MyClass(arg)` when `MyClass` has a generic constructor `<U> MyClass(U u)`.
- **Minimal fix**: Check explicit type args before `made`'s class name for `J_NEW`, and allow `ja_root` to enter non-diamond `J_NEW` when `q.ja_own_vars(cx, mut a, id) > 0`.

---

## False Alarms Checked

| Suspect | Location | Why Not a Bug |
| --- | --- | --- |
| `u8` overflow on `INF_V`/`INF_C` `ptr` | `java_infer.blood:66`, `89`, `109`, `382` | Guarded by `< 250` checks in `fresh`, `inf_capture`, and `inf_resolve` |
| `s.caps.push(c)` for non-wildcard args | `java_infer.blood:113-116`, `137` | Intentional padding so `CAP.ptr == base + i` stays aligned with `t.args[i]` |
| `s.any` possibly uninitialized in `show_in` | `java_infer.blood:162`, `166` | Both `INF_C` creation sites (`inf_capture:111`, `inf_resolve:387`) initialize `s.any` |
| `inf_same` ignoring `ptr` on `TY_INST` | `java_infer.blood:75-81` | `?` (`ptr=1`) and `? extends Object` (`ptr=0`) are semantically equivalent (§4.5.1) |
| `null` entering `v.low` and resolving `α = null` | `java_infer.blood:192`, `285` | `inf_below:192` returns early on `t.is_b("null")`; no other `inf_low` caller passes `null` |
| `at: u64 = 999` sentinel colliding with var index | `java_infer.blood:352` | Safe because `s.vars.len() < 250` |
| `reach()` missing a smaller sink SCC | `java_infer.blood:329-350` | Every `j` in `reach(i)` has `reach(j) ⊆ reach(i)`, so min-cardinality `reach(j)` is a sink SCC |
| `inf_lub` returning `Object` immediately at line 417 | `java_infer.blood:411`, `417` | `Object` is the least upper bound of any set containing `Object` |
| `inf_within` accepting `? super Foo <= ? extends Object` | `java_infer.blood:235` | Valid per JLS §4.5.1 (`? extends Object` is equivalent to `?`) |
| `inf_up` skipping wildcard args in pairwise incorporation | `java_infer.blood:306` | JLS §18.3.1 only equates non-wildcard type arguments (`a.args[k].w == 0 && b.args[k].w == 0`) |
| `inf_below` reducing `S <: CAP` with `low` to `S <: CAP.low` | `java_infer.blood:199-203` | Matches JLS §4.10.2 / §18.2.3 (`L <: CAP` implies `S <: CAP` iff `S <: L`) |
| Raw `List` → `List<?>` setting `s.raw = true` | `java_infer.blood:196`, `221` | Per JLS §5.1.9 & §18.2.2, raw `G` → `G<?>` is an unchecked conversion (only the *warning* is suppressed) |
| `s.raw = had` restored after `inf_call` | `java_infer.blood:867-868`, `892` | Correct per §18.5.2.1: uncheckedness is per invocation (only `s.wait` deferral breaks it, see B4) |
| `ja_put_into` not walking through `J_SWITCH` | `java_infer.blood:1693`, `1705` | Falls through to `ja_wanted` (`java_attr.blood:479-484`), which calls `ja_yields` and handles `J_SWITCH` |
| `inf_arg` returning early on `J_SWITCH` standalone check | `java_infer.blood:921` | Matches JLS §15.28.1: a `switch` expression in assignment/invocation context is always a poly expression |
| `inf_arg` no-oping on `J_ARRLIT` | `java_infer.blood:932` | Array initializers `{...}` are not valid standalone invocation arguments in Java |
| `ja_untyped` returning `false` for `() -> e` | `java_infer.blood:1026` | Matches JLS §15.27.1: zero-arg lambdas have no parameter types to infer |
| `eval(() -> 1)` hitting `s.wait` before `inf_gives` | `java_infer.blood:914`, `1635` | `() -> 1` is pertinent (`!ja_untyped`), so `inf_lambda` runs inline rather than via `s.wait` |
| `inf_waiting` on typed lambda wrapping untyped lambda | `java_infer.blood:1070`, `1145` | Outer `inf_lambda` pushes inner untyped lambda onto `s.wait`, which is processed in the next loop iteration |
| `inf_gives` boxing `long l = eval(s -> 1, "hi")` to `Long` | `java_infer.blood:958` | Matches JLS §18.5.2.1 when `α` has no proper lower bound in `B_2` |
| `ja_infer` not caching `a.inf.at` while `busy` | `java_infer.blood:1621` | Intentional guard against caching partial state during recursion |
| `inf_mref` on `new Box<>(...)` / `Box::new` losing class bounds | `java_infer.blood:1324` | Fresh vars are pushed and every `java_bounds(vars[i])` bound is added via `inf_below` |
| `inf_call` static method on generic class | `java_infer.blood:843-844` | `vars.len() > 0` check skips `S_STATIC`; static methods do not reference `own`'s type vars |
| `inf_equal` on `α[] = String[]` failing `a.k != b.k` | `java_infer.blood:253` | Arrays share `TY_BUILTIN`, `r={NONE,NONE}`, `args.len()==1`, so it recurses on `args[0]` |
| `inf_below` on `int[] <: α[]` / `int[] <: Object[]` | `java_infer.blood:208` | Rejected via `s.no(9)` as required by JLS §18.2.3 (primitive arrays are not subtypes of reference arrays) |
