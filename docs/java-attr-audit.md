# Java Attribution Audit (`engine/sem/java_attr.blood`)

Static JLS Ch. 4, 5, 14, and 15 audit of `engine/sem/java_attr.blood` (line numbers against `main` at `6bcdb06d`), including tightly coupled helpers in `engine/sem/java_const.blood`, `engine/sem/java_ex.blood`, `engine/sem/java_infer.blood`, `engine/sem/java_solve.blood`, and `engine/sem/java.blood` where they directly affect `jattr_*` results.

## Already Fixed on Existing Branches (Excluded from Open Bugs)

The following issues already have fixes on unmerged branches and are **not** re-reported as open bugs (partial overlaps are noted per finding below):

| Branch | Commit | Summary of fixes touching attribution |
| --- | --- | --- |
| `fix/3e-ls-throws-bugs-fix` | `db14724a` | `jattr_throws` (line 747): handles `W_SUPER`/`W_MIXED`/`W_EXTENDS Object` substitution on thrown type vars; `ja_solve` (line 1049): populates `TY_VAR.name` via `jty_var_name` so `java_bounds` finds bounds; `ja_actual` (lines 1091, 1095, 1101, 1109-1110): guards `inferred && t.known()`, falls back to `p.clone()`, and falls back to `b[0]` when `W_EXTENDS` does not fit `b[0]`; `java.blood`: `java_written` arg validation and `java_throws` comma/memo fixes. |
| `fix/3e-ls-java-attr-p2-p5-fix` | `5ed65aca` | `jattr_ty` (lines 165-166, 182): checks `has_unknown`/`java_has_lower` and `a.solving.contains(id)`; `ja_lam` (line 225): accepts `f.ok \|\| f.m.file != NONE`; `ja_call` (line 841): uses `result.args` and `java_erased` fallback for record varargs `elem`; `ja_elem` (lines 908-932): diamond/unknown/`null` fallbacks; `ja_sam` (lines 1291-1300): infers open `ps` as well as `ret` and sets `ok` only when all are known; `jattr_mref` (lines 1375-1395): adds `no_varargs` check (using `f.params.len() >= from`), `binds[i].known()`, and `has_unknown`/`null` erasure fallback. |
| `fix/3e-ls-ty-known-infer-fix` | `73272da3` | `Ty.known()` (`ty.blood`): rejects `r.file == NONE` for `TY_INST`/`TY_TYPE`/`TY_FUNC`; `ja_plain_call` (`java_infer.blood`): returns `(false, Ty {})` instead of short-circuiting on `s.bad`, `has_unknown`, or `java_has_lower`. |
| `fix/3e-ls-java-typed-lambda-fix` | `8726d9e0` | `java_typed_lambda` (`java.blood`): handles `final`, annotations, and `var` lambda parameters per JLS §15.27.1. |

---

## Findings Summary

| ID | Severity | Area | Location | Overlap |
| --- | --- | --- | --- | --- |
| H1 | High | `W_SUPER` stripped by `java_plain` in SAM typing | `jattr_sam:1221,1223`, `ja_sam:1292,1294,1298` | Partial: `5ed65aca` |
| H2 | High | `W_SUPER` stripped by `java_plain` in varargs `elem`/record `actual` | `ja_call:841,843`, `ja_elem:909,922,932`, `jattr_mref:1375,1391` | Partial: `5ed65aca` |
| H3 | High | Intersection receiver / multi-bound `TY_VAR` owner mismatch | `jattr_name:712`, `ja_part_with:732-739`, `ja_call:871`, `jattr_mref:1348` | None |
| H4 | High | Switch `when` guard treated as switch arm and given outer target type | `ja_arms:398-404`, `ja_wanted:482` | None |
| H5 | High | Conditional classification misclassifies `null`/mixed/`switch` arms | `ja_sort:334-359` | None |
| H6 | High | Void-compatible lambda around signature-polymorphic call returns `Object` | `ja_carried:269-276` | None |
| H7 | High | Unsigned underflow in `jattr_mref` varargs check | `jattr_mref:1364` | Partial: `5ed65aca` |
| H8 | High | `array::clone` unbound type ref misclassified as `JR_BOUND` | `jattr_mref:1344-1346` | None |
| H9 | High | Varargs record `R::new` skips `spread` and `elem` | `jattr_mref:1355-1357` | None |
| H10 | High | Missing cycle guard in `jattr_captures` for sibling local classes | `jattr_captures:1766-1791` | None |
| H11 | High | `ja_inferred` varargs underflow and unguarded `sym(h.r)` | `ja_inferred:1313,1317` | Partial: `73272da3` |
| H12 | High | Dereferencing `sym(r)` before `r.file != NONE` check | `ja_carries:253-254`, `ja_label:579`, `ja_may_hold:1501` | Mitigated by `73272da3` |
| M1 | Med | `ja_desc` and `java_erased` ignore `W_SUPER` | `ja_desc:1615-1621` (`java.blood:1952`) | None |
| M2 | Med | `ja_wanted` strips `W_SUPER` from `java_target` | `ja_wanted:496` | None |
| M3 | Med | `jattr_sam` decided path skips `has_unknown`/param checks | `jattr_sam:1215-1226` | Partial: `5ed65aca` |
| M4 | Med | `ja_sam` ignores `q.doubt` from `ja_inferred` | `ja_sam:1267-1284` | None |
| M5 | Med | `jattr_mref` skips validity checks and `y.parent != NONE` | `jattr_mref:1374,1396` | None |
| M6 | Med | `jattr_mref` return-type inference for `elem` skips `TY_VAR` / `array` | `jattr_mref:1388-1390` | None |
| M7 | Med | `values`/`valueOf` skip `K_ENUM` and arity checks | `ja_call:834-835`, `jattr_mref:1351-1352` | None |
| M8 | Med | `ja_part_spreads` uses substring `contains("...")` | `ja_part_spreads:898-903` | None |
| M9 | Med | Record default ctor `actual`/`site` bugs | `ja_call:843-844,870` | Partial: `5ed65aca` |
| M10 | Med | `ja_actual` misses raw constructors and implicit-`this` raw subtypes | `ja_actual:1079` | None |
| M11 | Med | `ja_asked` drops target type for default record constructor arguments | `ja_asked:995` | None |
| M12 | Med | `ja_sort` misclassifies explicit-type-arg generic calls | `ja_sort:355` | None |
| M13 | Med | `ja_sort_alone` conflates `short` and `char` (both rank 2) | `ja_sort_alone:382-385` | None |
| M14 | Med | Unmemoized `ja_sort` can blow up exponentially on nested ternaries | `ja_sort:329-359`, `ja_wanted:472` | None |
| M15 | Med | `J_CLASSLIT` mutates `c.args` without checking `c.k == TY_INST` | `jattr_ty:144` | None |
| M16 | Med | `ja_var_local` lacks cycle guard and skips `J_COND`/`J_SWITCH`/anon diamond | `jattr_ty:157` (`java_infer.blood:1865-1884`) | None |
| M17 | Med | `ja_imported` aborts on any unrelated unresolved `import static` | `ja_imported:616-617` | None |
| M18 | Med | `jattr_field_const` leaks caller `q.lam_given` into other files | `jattr_field_const:1521-1525` | None |
| M19 | Med | `ja_const` `J_CAST` ignores `q.doubt` from `jc_ty_j` | `ja_const:1445-1446` | None |
| M20 | Med | `ja_made` skips `q.doubt` and diamond handling for `outer.new Inner()` | `ja_made:1794-1800` | None |
| M21 | Med | `ja_into` keeps only first upper bound and overwrites `same` | `ja_into:946,961` | None |
| L1 | Low | `ja_imported` does not stop at `record` | `ja_imported:608` | None |
| L2 | Low | `ja_home` treats `Object` methods as interface members unconditionally | `ja_home:648` | None |
| L3 | Low | `ja_call` default `super()` missing token bounds / `up.r.file` check | `ja_call:778,782` | Partial: `73272da3` |
| L4 | Low | `ja_spreads` unguarded `y.r.file` and `java_bounds(x)[0]` | `ja_spreads:1155-1156` | Partial: `73272da3` |
| L5 | Low | `ja_solve` uses `Object` instead of type-param upper bound for `W_SUPER` | `ja_solve:1035` | None |
| L6 | Low | `ja_carries` omits `y.parent == NONE` | `ja_carries:255` | None |
| L7 | Low | `ja_from_mutf8` accepts malformed 3-byte UTF-8 sequences | `ja_from_mutf8:1576` | None |
| L8 | Low | `jk_as`/`jk_number` edge cases on NaN/Inf/oversized int literals | `java_const.blood:15,37-42,279` | None |
| L9 | Low | `jattr_binary` re-parses already-open file via `ja_other` | `jattr_binary:1650-1653` | None |
| L10 | Low | `ja_call` fallback does not verify `g.r` kind for `J_NEW` | `ja_call:794` | None |

---

## High Severity Findings

### H1 — `W_SUPER` wildcards stripped to their lower bound in SAM typing
- **Functions & lines**: `Q.jattr_sam` (lines 1221, 1223) and `Q.ja_sam` (lines 1292, 1294, 1298); interacts with `Q.java_sam` (`engine/sem/java.blood:3586-3595`).
- **JLS**: §4.5.1, §5.1.10 (Capture Conversion), §9.9 (Function Types).
- **Reproducer**:
  ```java
  import java.util.function.*;
  class C {
      Consumer<? super Integer> c = x -> { Object o = x; };
      Supplier<? super Integer> s = () -> new Object();
  }
  ```
- **Expected vs actual**: Capture conversion of `Consumer<? super Integer>` yields a type variable `CAP#1` whose upper bound is `Object` (or the declared upper bound of `T`), so the lambda parameter `x` has type `CAP#1` (erasing to `Object`), and `Supplier<? super Integer>` has return type `CAP#1` (upper bound `Object`). Because `java_sam` leaves `W_SUPER` intact in `f.args` and `java_plain` (`java.blood:3402`) clears `w` without replacing `W_SUPER` with the upper bound, `jattr_sam` and `ja_sam` report `Integer` instead of `Object` for both `x` and `s`'s return type.
- **Recommended fix**: Add a small helper (like `java_value` at `java.blood:3409`, but substituting the declared upper bound `java_bounds(p)[0]` when `p` is a bounded type parameter rather than always `Object`) and use it instead of `java_plain` on substituted parameter/return types in `jattr_sam` and `ja_sam`.
- **Branch overlap**: `fix/3e-ls-java-attr-p2-p5-fix` (`5ed65aca`) improves `ja_sam` for open `ps`/`ret` and `ok`, and `fix/3e-ls-throws-bugs-fix` (`db14724a`) applies the same pattern to `jattr_throws`, but neither fixes `jattr_sam:1221,1223` or `ja_sam:1292,1294,1298` for `W_SUPER`.

### H2 — `W_SUPER` stripped to lower bound in varargs `elem` and record `actual`
- **Functions & lines**: `Q.ja_call` (lines 841, 843), `Q.ja_elem` (lines 909, 922, 932), `Q.jattr_mref` (lines 1375, 1391).
- **JLS**: §4.5.1, §5.1.10, §15.12.2.4, §15.13.
- **Reproducer**:
  ```java
  class Box<T> { void addAll(T... xs) {} }
  class C {
      void f(Box<? super String> b) {
          b.addAll("a", "b"); // or Box<T> with upper bound <T extends Number>
      }
  }
  ```
- **Expected vs actual**: Substituting `T -> ? super String` produces a type with `w == W_SUPER` whose erasure/upper bound is `Object` (or the declared upper bound of `T`), not `String`. Calling `java_plain` strips `W_SUPER` and yields `String` directly. In `jattr_mref:1391`, `java_unify` (`java.blood:2438`) can likewise leave `binds[i]` with `w == W_SUPER`, which `java_plain` strips to the lower bound.
- **Recommended fix**: Replace `java_plain(s)` with upper-bound resolution when `s.w == W_SUPER || s.w == W_MIXED` (or `s.w == W_EXTENDS && is_java(s, JV_OBJECT)`), mirroring the fix `db14724a` applied in `jattr_throws`/`ja_actual`.
- **Branch overlap**: `fix/3e-ls-java-attr-p2-p5-fix` (`5ed65aca`) adds `result.args`/`java_erased` fallbacks in `ja_call:841`, `ja_elem`, and `jattr_mref:1391`, but still calls `java_plain` without checking `W_SUPER`.

### H3 — Wrong qualifying `site` for intersection types and multi-bound type variables
- **Functions & lines**: `Q.jattr_name` (line 712), `Q.ja_part_with` (lines 732-739), `Q.ja_call` (line 871), `Q.jattr_mref` (line 1348).
- **JLS**: §4.4, §4.6, §4.9, §13.1.
- **Reproducer**:
  ```java
  class A {}
  interface B { void b(); int K = 1; }
  class C {
      <T extends A & B> void call(T t) {
          t.b();
          int x = t.K;
      }
      void castCall(Object o) {
          ((A & B) o).b();
          int y = ((A & B) o).K;
      }
  }
  ```
- **Expected vs actual**: Calling `b()` or referencing `K` on `T extends A & B` or `(A & B) o` must qualify the member with `B` (the component type that declares/inherits it). `ja_part_with` only inspects `t.is_b("&")` and returns `TY_VAR(T)` unchanged when `t.k == TY_VAR`; `ja_desc` (line 1611) then erases `T` to its first bound `LA;` instead of `LB;`, producing the wrong owner descriptor (e.g., invoking `B.b` on `A`). In addition, `jattr_name:712` and `jattr_mref:1348` do not call `ja_part_with` at all, so `((A & B) o).K` and `((A & B) o)::b` also keep the intersection type and erase to `LA;`.
- **Recommended fix**: Extend `ja_part_with` to handle `t.k == TY_VAR` by inspecting `q.java_bounds(t)` and selecting the first bound that is/subtypes `own` (or `Object` when `own` is `Object`). Call `q.ja_part_with(ja_inst(recv), own)` in `jattr_name:712` and `q.ja_part_with(ja_inst(on), own)` in `jattr_mref:1348`.
- **Branch overlap**: None.

### H4 — Switch `when` guard treated as a switch arm and given the outer target type
- **Functions & lines**: `ja_arms` (lines 398-404) and `Q.ja_wanted` (line 482).
- **JLS**: §14.11.1, §15.28.1.
- **Reproducer**:
  ```java
  class C {
      String f(Object o) {
          return switch (o) {
              case String s when (switch (s.length()) { default -> true; }) -> s;
              default -> "";
          };
      }
  }
  ```
- **Expected vs actual**: Per `engine/syn/java_tree.blood:68,709-715`, when `JF_GUARD` is set on a `J_CASE`, child `c.x` is the guard expression (`boolean`) and statements/rule body start at `c.x + 1`. `ja_arms` starts iterating at `c.x`, so a guard that is a `J_SWITCH` expression is pushed into `arms` as if it were a value-producing arm of the outer switch (polluting `ja_alone` and `ja_sort`). In `ja_wanted:482`, `p.k == J_CASE && at < p.x.to_u64()` fails to exclude the guard index `p.x`, so the guard receives the outer switch's target type (`String`) instead of `boolean`.
- **Recommended fix**: Compute `let start = c.x.to_u64() + (if c.f & JF_GUARD != 0 { 1u64 } else { 0 })` in `ja_arms` and check `at < p.x.to_u64() + (if p.f & JF_GUARD != 0 { 1u64 } else { 0 })` in `ja_wanted`.
- **Branch overlap**: None.

### H5 — `ja_sort` misclassifies `null`, mixed numeric/`boolean`, and nested `switch` conditionals as standalone
- **Functions & lines**: `Q.ja_sort` (lines 334-359).
- **JLS**: §15.25, §15.25.1, §15.25.2, §15.25.3, §15.28.1.
- **Reproducer**:
  ```java
  class C {
      void f(boolean c, int k) {
          Object a = c ? 1 : true;
          Object b = c ? null : 1;
          Object d = c ? null : true;
          Object e = c ? switch (k) { case 1 -> 1; default -> 2; } : 3;
      }
  }
  ```
- **Expected vs actual**: Under JLS §15.25:
  - A boolean conditional requires *both* arms convertible to `boolean`.
  - A numeric conditional requires *both* arms convertible to numeric types and standalone (not poly expressions such as `switch` expressions).
  - All four examples above are **reference conditional expressions** (poly expressions), so in assignment context `Object` their type is `Object` (and in `Object` vs `Integer` overload resolution, `Object` applies).
  `ja_sort` lumps `boolean` and all numeric types into a single `JS_PRIM`, ignores `JS_NULL` unless *all* arms are `null`, and recurses into `J_SWITCH` returning `JS_PRIM` when its arms are numeric/boolean. As a result, `ja_poly` skips `ja_wanted` and computes standalone types (`Integer`, `Boolean`, or `lub(Integer, Boolean)`) instead of `Object`.
- **Recommended fix**: Split `JS_PRIM` into `JS_BOOL` and `JS_NUM`, return `JS_OTHER` when `null` is mixed with `JS_BOOL`/`JS_NUM` or when `JS_BOOL` is mixed with `JS_NUM`, and return `JS_OTHER` directly for `J_SWITCH` inside a `J_COND`.
- **Branch overlap**: None.

### H6 — Void-compatible lambda wrapping a signature-polymorphic call returns `Object`
- **Functions & lines**: `Q.ja_carried` (lines 269-276).
- **JLS**: §15.12.3, §15.27.2.
- **Reproducer**:
  ```java
  import java.lang.invoke.MethodHandle;
  class C {
      void f(MethodHandle mh) {
          Runnable r = () -> mh.invokeExact();
      }
  }
  ```
- **Expected vs actual**: Per JLS §15.12.3, when a signature-polymorphic method invocation is a statement expression (including the body of a void-compatible expression lambda), its symbolic return descriptor is `void` (`()V`). `ja_carried` checks `p.k == J_EXPR` and `p.k == J_CAST`, but an expression lambda's body sits directly under `J_LAMBDA`, so `ja_carried` returns `Object` (`()Ljava/lang/Object;`), which produces the wrong bytecode descriptor.
- **Recommended fix**: In `ja_carried`, handle `p.k == J_LAMBDA` by checking `q.jattr_sam(cx, mut a, k)` and returning `Ty.builtin("void")` when `f.ok && f.ret.is_b("void")`.
- **Branch overlap**: None.

### H7 — Unsigned integer underflow in `jattr_mref` varargs calculation
- **Functions & lines**: `Q.jattr_mref` (line 1364).
- **JLS**: §15.13.1, §15.13.2.
- **Reproducer**:
  ```java
  import java.util.function.Supplier;
  class A { void m(String... xs) {} }
  class C {
      // Invalid method reference: unbound varargs method with 0 SAM params.
      Supplier<Object> s = A::m;
  }
  ```
- **Expected vs actual**: When `k == JR_UNBOUND` (`from == 1`) and `f.params.len() == 0`, `let given = f.params.len() - from` underflows `u64` (panic in checked builds, `u64::MAX` in wrapping builds).
- **Recommended fix**: Guard `if f.params.len() < from { return JMref {} }` before computing `given`.
- **Branch overlap**: `fix/3e-ls-java-attr-p2-p5-fix` (`5ed65aca`) guards `f.params.len() >= from` at line 1418 (`no_varargs`) inside `if spread`, which is too late — line 1364 runs unconditionally before `if spread`.

### H8 — `array::clone` unbound method reference misclassified as `JR_BOUND`
- **Functions & lines**: `Q.jattr_mref` (lines 1344-1346).
- **JLS**: §10.7, §15.13.1.
- **Reproducer**:
  ```java
  import java.util.function.Function;
  class C {
      Function<int[], int[]> f = int[]::clone;
  }
  ```
- **Expected vs actual**: `int[]::clone` is an unbound reference (`JR_UNBOUND`, receiver passed as the functional parameter), while `arr::clone` is a bound reference (`JR_BOUND`, receiver captured). Line 1345 returns `k: JR_BOUND` unconditionally whenever `on.is_b("array") && t.h == JX_CLONE`.
- **Recommended fix**: Use `k: if is_type { JR_UNBOUND } else { JR_BOUND }` (and verify `f.params.len()` matches `1` vs `0`).
- **Branch overlap**: None.

### H9 — Varargs record constructor reference `R::new` drops `spread` and `elem`
- **Functions & lines**: `Q.jattr_mref` (lines 1355-1357).
- **JLS**: §8.10.4, §15.13.1.
- **Reproducer**:
  ```java
  import java.util.function.BiFunction;
  record R(String... xs) {}
  class C {
      BiFunction<String, String, R> f = R::new;
  }
  ```
- **Expected vs actual**: `R` has an implicit canonical constructor `R(String...)` (`is_type_kind(y.kind)`). Unlike `ja_call` (lines 840-841), `jattr_mref` returns `JMref { k: JR_CTOR, r: h.r, site, params: ps, ret: Ty.builtin("void") }` with `spread: false` and `elem: Ty {}`. A back end would emit a direct 2-arg call to `R.<init>([Ljava/lang/String;)V` instead of packing arguments into `new String[2]`.
- **Recommended fix**: Check `y.flags & S_RECORD != 0 && ps.len() > 0 && q.ja_part_spreads(h.r)` in `jattr_mref:1355-1357` and run the same `spread`/`elem` computation used for normal varargs methods (with `from = 0`).
- **Branch overlap**: None.

### H10 — Infinite recursion in `jattr_captures` for mutually referencing sibling local classes
- **Functions & lines**: `Q.jattr_captures` (lines 1766-1791) and `Q.ja_cap_class` (lines 1803-1816).
- **JLS**: §14.3, §15.9.
- **Reproducer**:
  ```java
  class C {
      void f(int x) {
          class A { int g() { return x; } Object make() { return new B(); } }
          class B { Object make() { return new A(); } }
      }
  }
  ```
- **Expected vs actual**: `ja_cap_class` only guards against `d` being an ancestor of `root` (line 1812). For sibling local classes `A` and `B`, `jattr_captures(A)` does not insert an in-progress entry into `a.caps` before recursing, so `A -> B -> A -> ...` overflows the stack.
- **Recommended fix**: Maintain an in-progress `Vec<u32>` (similar to `a.solving` / `a.inf.busy`) in `JAttr` for `jattr_captures`, returning `.None` (or deferring) on cycle detection.
- **Branch overlap**: None.

### H11 — `ja_inferred` varargs underflow and unguarded `sym(h.r)`
- **Functions & lines**: `Q.ja_inferred` (lines 1313, 1317).
- **JLS**: §15.12.2, §18.5.2.
- **Reproducer**: Triggered by incomplete/malformed varargs method symbols (`y.pmax == 255` with `ps.len() == 0`) or an `ex_find` hit with `h.ok == true` and `h.r.file == NONE` on a call containing a lambda/method-ref argument.
- **Expected vs actual**: Line 1313 accesses `q.w.x.sym(h.r)` without checking `h.r.file != NONE`, and line 1317 evaluates `ps[ps.len() - 1]` without checking `ps.len() > 0` (compare `ja_call:848`, which guards `y.pmax > 0 && ps.len() == 0`).
- **Recommended fix**: Guard `h.r.file != NONE` at line 1313 and `if ps.len() == 0 { return Ty {} }` before indexing `ps[ps.len() - 1]` at line 1317.
- **Branch overlap**: `fix/3e-ls-ty-known-infer-fix` (`73272da3`) hardens `Ty.known()`, not `JHit.r.file`.

### H12 — `q.w.x.sym(...)` / `q.w.x.files[...]` accessed before `r.file != NONE` check
- **Functions & lines**: `Q.ja_carries` (lines 253-254), `Q.ja_label` (line 579), `Q.ja_may_hold` (line 1501).
- **Expected vs actual**:
  - `ja_carries:253` executes `let y = q.w.x.sym(on.r)` *before* `if on.r.file == NONE { return false }` on line 254.
  - `ja_label:579` checks `on.k != TY_INST || q.w.x.sym(on.r).kind != K_ENUM` without checking `on.r.file != NONE`.
  - `ja_may_hold:1501` calls `q.is_java(t, JV_STRING)`, which indexes `q.w.x.files[t.r.file.to_u64()]` without checking `t.r.file != NONE`.
- **Recommended fix**: Swap lines 253 and 254 in `ja_carries`, and check `r.file != NONE` (along with merging `73272da3`) in `ja_label` and `ja_may_hold`.
- **Branch overlap**: Mitigated by `fix/3e-ls-ty-known-infer-fix` (`73272da3`), which makes `Ty.known()` reject `r.file == NONE` for `TY_INST`.

---

## Medium Severity Findings

### M1 — `ja_desc` and `Q.java_erased` ignore `W_SUPER`
- **Functions & lines**: `Q.ja_desc` (lines 1615-1621) and `Q.java_erased` (`engine/sem/java.blood:1952`).
- **JLS**: §4.6, §5.1.10.
- **Reproducer**: Passing a `TY_INST` carrying `w == W_SUPER` (e.g., `? super String`) to `jattr_desc` or `java_erased`.
- **Expected vs actual**: Both drop `t.w` and return `L.../String;` instead of `Ljava/lang/Object;`.
- **Recommended fix**: Return `Ljava/lang/Object;` / `q.java_lang("Object")` when `t.w == W_SUPER || t.w == W_MIXED`.

### M2 — `ja_wanted` strips `W_SUPER` from `java_target`
- **Functions & lines**: `Q.ja_wanted` (line 496).
- **JLS**: §5.3, §15.25.3, §15.28.1.
- **Expected vs actual**: `t = java_plain(t)` turns a `? super Foo` target into `Foo` instead of `Object` (or unknown `Ty {}`).
- **Recommended fix**: If `t.w == W_SUPER || t.w == W_MIXED`, return `(true, Ty {})` (or `q.java_lang("Object")` if unbounded).

### M3 — `jattr_sam` decided path does not validate `has_unknown` or parameter types
- **Functions & lines**: `Q.jattr_sam` (lines 1215-1226).
- **JLS**: §9.9, §15.27.3.
- **Expected vs actual**: Line 1224 only checks `if q.doubt || !ret.known() { return JSam {} }`, allowing `ok: true` when `ret` contains an unknown nested type argument or when any `ps[i]` is unknown or contains an unknown nested type argument.
- **Recommended fix**: Require `!has_unknown(ret)` and `p.known() && !has_unknown(p)` for all `p` in `ps`, matching `5ed65aca`'s check in `ja_sam`.
- **Branch overlap**: `fix/3e-ls-java-attr-p2-p5-fix` (`5ed65aca`) fixes `ja_sam`, not the `if decided` path in `jattr_sam`.

### M4 — `ja_sam` trusts `ja_inferred` without checking `q.doubt`
- **Functions & lines**: `Q.ja_sam` (lines 1267-1284).
- **JLS**: §18.5.2.2.
- **Expected vs actual**: Line 1269 checks `if full.known() && full.r == to.r && full.args.len() == to.args.len()` without `!q.doubt` (unlike line 1298, which does check `!q.doubt`). Doubtful inferences from `ja_inferred` can fill open type arguments in `to`.
- **Recommended fix**: Add `!q.doubt &&` to line 1269.

### M5 — `jattr_mref` omits `site`/`ret`/`params` validity checks and `y.parent != NONE`
- **Functions & lines**: `Q.jattr_mref` (lines 1374, 1396).
- **Expected vs actual**: Unlike `jattr_call` (lines 756-759), `jattr_mref` returns a non-`JR_NONE` `JMref` even when `site`, `ret`, or any `params[i]` is unknown. Line 1374 also constructs `Ref { file: h.r.file, sym: y.parent }` without guarding `y.parent != NONE`.
- **Recommended fix**: Validate `y.parent != NONE` before line 1374 and validate `site.known()`, `ret.known()`, and `params[i].known()` before returning.

### M6 — `jattr_mref` return-type inference for varargs `elem` skips `TY_VAR` and `array`
- **Functions & lines**: `Q.jattr_mref` (lines 1388-1390).
- **JLS**: §15.13.2, §18.5.2.
- **Reproducer**:
  ```java
  import java.util.function.Function;
  class C {
      static <T> T[] toArr(T... xs) { return xs; }
      Function<Object, String[]> f = C::toArr; // return constraint gives T = String
  }
  ```
- **Expected vs actual**: Line 1388 checks `if gives.k == TY_INST && f.ret.k == TY_INST && has_var(gives, h.r)`, skipping `gives.k == TY_VAR` and `gives.is_b("array")`.
- **Recommended fix**: Also handle `gives.k == TY_VAR && gives.r == h.r` and matching array dimensions via `q.java_unify(gives, f.ret, h.r, mut more, 1)`.

### M7 — Enum synthetic `values()` / `valueOf(String)` skip `K_ENUM` and arity checks
- **Functions & lines**: `Q.ja_call` (lines 834-835) and `Q.jattr_mref` (lines 1351-1352).
- **JLS**: §8.9.3.
- **Expected vs actual**: When `is_type_kind(y.kind)`, neither checks `y.kind == K_ENUM` or expected parameter count (`0` for `values`, `1` for `valueOf`).
- **Recommended fix**: Require `y.kind == K_ENUM` and matching arity (`n.n == (if n.f & JF_RECV != 0 { 1 } else { 0 })` / `+ 1` for `valueOf` in `ja_call`, and `f.params.len() == 0` / `1` in `jattr_mref`).

### M8 — `ja_part_spreads` uses raw substring `contains("...")`
- **Functions & lines**: `Q.ja_part_spreads` (lines 898-903).
- **JLS**: §8.10.1.
- **Reproducer**:
  ```java
  @interface Note { String value(); }
  record R(@Note("...") String s) {}
  ```
- **Expected vs actual**: `f.str_of(f.syms[last].ty).contains("...")` returns `true` for a non-varargs record component whose type annotation string literal contains `...`.
- **Recommended fix**: Check for a top-level trailing `...` outside quotes/annotations/generics rather than `contains("...")`.

### M9 — Record default constructor `actual` and `site` lose/mismatch type args
- **Functions & lines**: `Q.ja_call` (lines 843-844, 870).
- **Expected vs actual**: Line 843 checks `if result.k == TY_INST` without `&& result.r == h.r` (unlike `5ed65aca`'s fix on line 841), and lines 844 and 870 drop `result.args` from `site` for diamond instantiations (`new Box<>(...)`).
- **Recommended fix**: Check `result.k == TY_INST && result.r == h.r` on line 843 and populate `site.args` from `result.args` when `h.args.len() == 0 && result.k == TY_INST && result.r == h.r`.

### M10 — `ja_actual` misses raw generic constructors and implicit-`this` raw subtypes
- **Functions & lines**: `Q.ja_actual` (line 1079).
- **JLS**: §4.8.
- **Reproducer**:
  ```java
  class Box<T> { <U> Box(T t, U u) {} }
  class C { Box b = new Box("a", 1); }
  ```
- **Expected vs actual**: `raw` requires `recv.k == TY_INST`, so raw `new Box("a", 1)` (`recv` is `Ty {}`) and implicit-`this` calls inside `class Sub extends Box` do not erase method/constructor type parameters in `actual`.
- **Recommended fix**: Also treat `n.k == J_NEW && !ja_diamond(cx, a.c.tree.node(a.c.tree.kid(n, 0))) && args.len() == 0 && q.java_arity(own) > 0` as raw.

### M11 — `ja_asked` drops target type for arguments to default record constructors
- **Functions & lines**: `Q.ja_asked` (line 995).
- **JLS**: §8.10.4, §15.9.
- **Reproducer**:
  ```java
  import java.util.List;
  record R(List<String> xs) {}
  class C { R r = new R(List.of()); }
  ```
- **Expected vs actual**: When `R` has no explicit constructor, `ex_find` returns `h.r = R` (`K_CLASS`, not `is_callable`), so line 995 returns `(true, Ty {})` instead of extracting the component parameter type from `q.jp_parts(h.r)`.
- **Recommended fix**: Handle `p.k == J_NEW && q.w.x.sym(h.r).flags & S_RECORD != 0` by building `ps` from `q.jp_parts(h.r)`.

### M12 — `ja_sort` misclassifies explicit-type-argument generic calls as poly
- **Functions & lines**: `Q.ja_sort` (line 355).
- **JLS**: §15.12, §15.25.2.
- **Reproducer**:
  ```java
  class C {
      static <T> T id(T x) { return x; }
      void f(boolean c) {
          var r = c ? C.<Integer>id(1) : (short) 2; // standalone numeric -> int
      }
  }
  ```
- **Expected vs actual**: `C.<Integer>id(1)` has explicit type arguments, so it is a standalone expression of type `Integer`, not a poly expression. Line 355 checks `h.ret.k == TY_VAR && h.ret.r == h.r` without checking whether explicit type arguments were written (`!is_punct(cx.toks[n.t.to_u64() - 1], GT)`).
- **Recommended fix**: Only treat a generic method returning its own `T` as poly when no explicit type arguments are present.

### M13 — `ja_sort_alone` conflates `short` and `char` via shared rank `2`
- **Functions & lines**: `Q.ja_sort_alone` (lines 382-385).
- **JLS**: §15.25.2, §15.28.1.
- **Expected vs actual**: `java_rank_of` (`java_ex.blood:170`) assigns rank `2` to both `short` and `char`. In `ja_sort_alone`, `lows = [Short, Character]` passes `r == rank` and returns `JS_PRIM`, even though `lub(Short, Character)` is not a numeric type.
- **Recommended fix**: Compare unboxed primitive names (or distinct ids for `short` vs `char`) rather than `java_rank_of`.

### M14 — Unmemoized `ja_sort` can take exponential time on nested conditionals
- **Functions & lines**: `Q.ja_sort` (lines 329-359), `Q.ja_wanted` (line 472).
- **Expected vs actual**: `ja_wanted` on a `J_COND` arm invokes `ja_sort(pi)` on the enclosing conditional without caching; with `d` nested conditionals, `ja_sort` walks overlapping subtrees repeatedly (`O(2^d)` in pathological chains such as `c1 ? (c2 ? ... : b) : (c3 ? ... : d)`).
- **Recommended fix**: Memoize `ja_sort(id, below)` per `JAttr` (cleared/skipped while `a.solving.len() > 0 || a.inf.busy.len() > 0`).

### M15 — `J_CLASSLIT` writes `c.args = [e]` without checking `c.k == TY_INST`
- **Functions & lines**: `Q.jattr_ty` (line 144).
- **Expected vs actual**: If `q.java_lang("Class")` fails to resolve (`Ty {}`), line 144 sets `c.args = [e]` on `TY_UNKNOWN` and returns it (unlike line 147 right below, which checks `if c.k == TY_INST`).
- **Recommended fix**: Add `if c.k == TY_INST { c.args = [e]; return c }` to match line 147.

### M16 — `ja_var_local` lacks cycle protection and skips `J_COND`/`J_SWITCH`/anonymous diamond
- **Functions & lines**: `Q.jattr_ty` (line 157), `Q.jattr_local` (line 1189), calling `ja_var_local` (`engine/sem/java_infer.blood:1865-1884`).
- **JLS**: §14.4.1, §14.14.2.
- **Reproducer**:
  ```java
  class C {
      void f(boolean c) {
          var bad = bad; // self-referential (invalid Java) -> stack overflow
          var x = c ? new Box<>(1) : new Box<>(2);
          var y = switch (1) { default -> new Box<>(1); };
      }
  }
  ```
- **Expected vs actual**:
  1. `ja_var_local` has no busy/visited guard on variable node `id`, so `var x = x;` or `var x = f(x);` recurses infinitely.
  2. `ja_inferred_new` only recognizes `J_CALL` and non-anonymous diamond `J_NEW`, so `J_COND`, `J_SWITCH`, and anonymous diamond `J_NEW` fall back to the older text-based `jc_ty_j`/`local_ty` path instead of `JAttr` inference. (Record pattern `var` bindings `case Point(var a, var b)` likewise fall through.)
- **Recommended fix**: Guard `ja_var_local` with a busy set on `id`, and include `J_COND`, `J_SWITCH`, and anonymous diamond `J_NEW` when appropriate (returning `(true, Ty {})` on cycles).

### M17 — `ja_imported` aborts on any unrelated unresolved `import static`
- **Functions & lines**: `Q.ja_imported` (lines 616-617).
- **JLS**: §7.5.3, §7.5.4.
- **Reproducer**:
  ```java
  import static com.missing.Missing.*;
  import static java.lang.Math.max;
  class C { int m(int a, int b) { return max(a, b); } }
  ```
- **Expected vs actual**: Because `com.missing.Missing` cannot be resolved, line 616 returns `Ty {}` for the whole file, breaking `ja_home` even for `Math.max` (explicit single-static import). Line 617 also calls `java_is_sub(c.r, own)` without checking `c.k == TY_INST && c.r.file != NONE`.
- **Recommended fix**: Check `if c.k != TY_INST || c.r.file == NONE { i = e; continue }` and only return `Ty {}` for unresolved wildcard imports when no single-static match was found (matching JLS §7.5.3 precedence).

### M18 — `jattr_field_const` does not save/clear `q.lam_given` across files
- **Functions & lines**: `Q.jattr_field_const` (lines 1521-1525).
- **Expected vs actual**: While evaluating a constant field initializer in another file `r.file`, `q.lam_given` still holds `(byte_offset, Ty)` entries from the caller file. Because `q.lam_given` is not keyed by file, a token in `r.file` at the same byte offset could accidentally match a lambda parameter from the caller file.
- **Recommended fix**: Swap `q.lam_given` with `[]` before calling `ja_field_in` and restore it afterward.

### M19 — `ja_const` `J_CAST` ignores `q.doubt` from `jc_ty_j`
- **Functions & lines**: `Q.ja_const` (lines 1445-1446).
- **JLS**: §15.29.
- **Expected vs actual**: `q.ja_const_as(x, q.jty_to(j))` does not check whether `q.jc_ty_j` set `q.doubt = true`, allowing a doubtful cast target type to fold to a constant value.
- **Recommended fix**: Check `if q.doubt { return .Unknown }` before calling `ja_const_as`.

### M20 — `ja_made` skips `q.doubt` and diamond handling for `outer.new Inner()`
- **Functions & lines**: `Q.ja_made` (lines 1794-1800).
- **JLS**: §15.9.
- **Expected vs actual**: For `JF_RECV != 0`, line 1795 returns `q.jattr_ty(cx, mut a, a.c.tree.kid(n, 0))` directly, skipping the `q.doubt` check; if `kid(n, 0)` is a diamond anonymous type `outer.new Inner<>() {}`, `jattr_ty` routes through `ja_diamond_ty`, which can fail to return the class symbol `r` even though `ja_made` only needs the class symbol regardless of type arguments.
- **Recommended fix**: Resolve the base class symbol for `outer.new Inner(...)` without requiring diamond type argument inference, and return `Ty {}` when `q.doubt` is set.

### M21 — `ja_into` keeps only the first upper bound and overwrites `same`
- **Functions & lines**: `Q.ja_into` (lines 946, 961).
- **JLS**: §18.2.3, §18.5.2.
- **Expected vs actual**: When a method type parameter `T` occurs more than once in the return type (e.g., `Pair<T, T>` or `Map<? extends T, ? extends T>`), `out.most[i]` only stores the first upper bound and `out.same[i]` silently overwrites previous equality constraints even if they conflict (`Map<String, Integer>`).
- **Recommended fix**: For conflicting `same[i]` constraints, clear/invalidate `same[i]` (or record ambiguity) instead of overwriting; for multiple `most[i]`, keep the narrower subtype when one fits the other.

---

## Low Severity Findings / Cleanup

- **L1 — `ja_imported` does not stop at `record` (line 608):** Scans past `record` declaration headers to the end of the file (add `t.h == hash(b"record")` to the break condition).
- **L2 — `ja_home` treats `Object` methods as interface members unconditionally (line 648):** Minor edge case for `protected` `Object` methods (`clone`, `finalize`) referenced from an interface body.
- **L3 — `ja_call` default `super()` checks (lines 778, 782):** `cx.toks[n.t.to_u64() + 2]` has no bounds check on truncated input, and `up.r.file != NONE` is not checked before `q.w.x.sym(up.r)` (partially mitigated by `73272da3`).
- **L4 — `ja_spreads` defensive guards (lines 1155-1156):** Line 1155 calls `q.w.x.sym(y.r)` without checking `y.r.file != NONE` (mitigated by `73272da3`); line 1156 indexes `q.java_bounds(x)[0]` without checking `len() > 0` (currently safe because `java_bounds` appends `Object` when empty at `java.blood:664`).
- **L5 — `ja_solve` `W_SUPER` bound (line 1035):** Uses `q.java_lang("Object")` for `g.w == W_SUPER` even if type parameter `i` has an explicit non-`Object` upper bound `<T extends Number>`.
- **L6 — `ja_carries` nesting check (line 255):** Does not check `y.parent == NONE` when matching `MethodHandle` / `VarHandle` in `java.lang.invoke`.
- **L7 — `ja_from_mutf8` validation (line 1576):** The 3-byte branch does not verify `c & 0xf0 == 0xe0` or continuation-byte masks `(b & 0xc0) == 0x80`.
- **L8 — `jk_as` / `jk_number` edge cases (`engine/sem/java_const.blood:15,37-42,279`):** `jk_number` wraps silently in `u64` on oversized (illegal) integer literals instead of returning `.Unknown`. `JConst.int` / `jk_as` rely on `f64.to_i64()` matching JLS §5.1.3 (`NaN -> 0`, saturation to `MIN_VALUE`/`MAX_VALUE`) without explicit NaN/Inf guards.
- **L9 — `jattr_binary` re-parses current file via `ja_other` (lines 1650-1653):** Calling `jattr_binary` on a local/anonymous class opens a second `JAttr` from `q.text(r.file)` when `r.file` is already open in the caller's `JAttr`.
- **L10 — `ja_call` fallback does not check symbol kind for `J_NEW` (line 794):** Does not assert `is_callable(sym.kind) || is_type_kind(sym.kind)` before constructing `JHit { r: g.r, ok: true }`.
