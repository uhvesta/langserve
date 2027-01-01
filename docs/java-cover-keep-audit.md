# Java Switch Coverage (`java_cover.blood`) and Dependency Memo (`java_keep.blood`) Audit

Audit baseline: `main` (`6bcdb06d`).
Scope: `engine/sem/java_cover.blood` (with directly coupled dominance and enhanced-switch checks in `engine/sem/java_check.blood`), and `engine/sem/java_keep.blood` (with directly coupled caller sites in `engine/sem/java.blood`, `engine/sem/expr.blood`, and `engine/sem/scope.blood`).
Method: pure static review against the Java Language Specification (JLS SE 21 §4.5.1, §4.8, §5.5, §6.6, §8.1.6, §14.11.1, §14.11.1.1, §14.11.2, §14.30) and existing repository code. No build, test, or external compiler commands were run.

## Already Fixed on `fix/3e-ls-java-cover-ex-fixes` (`8d0f035f`, not yet on `main`)

The following 5 issues are already addressed by commit `8d0f035f` and are excluded from the open findings below:

1. `engine/sem/java_cover.blood:146` (`Q.jp_covers`): boxed `java.lang.Boolean` exhaustiveness fixed by checking `q.java_unboxed(t).is_b("boolean")` instead of `t.is_b("Boolean")`.
2. `engine/sem/java_cover.blood:270-280` (`Q.jc_full`): qualified enum constant (`J_FIELD`) verified via `q.java_ref(cx, en.t.to_u64())` when the selector type `on` is `K_ENUM`. (Note: the sealed-supertype and multi-enum case remains open — see **COV-H1**.)
3. `engine/sem/java_ex.blood:780` (`Q.java_casts`): rejects `void` as cast target or source (`MISFIT`).
4. `engine/sem/java_ex.blood:831-865` (`Q.java_casts`, `Q.java_sealed_casts`): checks permitted subtypes of sealed types for impossible interface casts.
5. `engine/sem/java_ex.blood:870` (`Q.java_apart`): uses `q.java_same(a, b) == MISFIT` instead of checking only `a.r != b.r && !q.same_name(a.r, b.r)`.

## Summary Table

| ID | Severity | Area | Function(s) | Location |
|----|----------|------|-------------|----------|
| COV-H1 | High | Switch exhaustiveness | `Q.jc_full`, `Q.jp_covers` | `engine/sem/java_cover.blood:151-155, 253, 270-280` |
| COV-H2 | High | Record exhaustiveness | `Q.jp_covers` | `engine/sem/java_cover.blood:180` |
| COV-H3 | High | Generic patterns | `Q.jp_covers` | `engine/sem/java_cover.blood:91-96, 169-175` |
| COV-H4 | High | Generic record wildcard | `Q.jp_covers` | `engine/sem/java_cover.blood:162` |
| COV-H5 | High | Generic sealed subtypes | `Q.jp_subs` | `engine/sem/java_cover.blood:217-221, 229-236` |
| COV-H6 | High | Sealed apartness | `Q.jp_subs` | `engine/sem/java_cover.blood:217` |
| DOM-H1 | High | Pattern dominance | `Q.jc_switch` | `engine/sem/java_check.blood:2705, 2716` |
| DOM-H2 | High | Pattern dominance | `Q.jc_switch` | `engine/sem/java_check.blood:2664-2672, 2722-2730, 2753-2761` |
| DOM-H3 | High | Record dominance | `Q.jc_recpat`, `Q.jc_switch` | `engine/sem/java_check.blood:864-866, 2708, 2716` |
| DOM-H4 | High | Default/pattern order | `Q.jc_switch` | `engine/sem/java_check.blood:2664-2672` |
| DOM-H5 | High | Enhanced switch check | `Q.jc_switch` | `engine/sem/java_check.blood:2820` |
| KEEP-H1 | High | Depth-bounded cache | `Q.range_ty`, `Q.java_ref_absent`, `Q.java_ref`, `Q.local_ty` | `engine/sem/java.blood:4344, 4542, 4565`; `engine/sem/scope.blood:350` |
| KEEP-H2 | High | `jk_free` flags dropped | `Q.jk_free` callers | `engine/sem/java_keep.blood:444-451`; `engine/sem/expr.blood:45`; `engine/sem/java.blood:4329, 4587`; `engine/sem/scope.blood:350, 371` |
| KEEP-H3 | High | `q.dep` depth skew | `Q.java_line` | `engine/sem/java.blood:768-850` |
| KEEP-H4 | High | Cache promotion leak | `Q.expr` | `engine/sem/expr.blood:41` |
| COV-M1 | Med | Raw/extra-param sealed | `Q.jp_subs` | `engine/sem/java_cover.blood:239-245` |
| COV-M2 | Med | Sealed apartness gaps | `Q.jp_subs` | `engine/sem/java_cover.blood:212-236` |
| COV-M3 | Med | Permits visibility context | `Q.jp_permits` | `engine/sem/java_cover.blood:41-62` |
| COV-M4 | Med | Early `FULL_WHO` exit | `Q.jp_covers` | `engine/sem/java_cover.blood:113, 122, 131, 139, 191` |
| COV-M5 | Med | Primitive vs boxed switch | `Q.jc_full`, `Q.jp_covers` | `engine/sem/java_cover.blood:95, 285` |
| KEEP-M1 | Med | Unsigned wrap risk | `Q.jk_free` | `engine/sem/java_keep.blood:448-450` |
| KEEP-M2 | Med | `u32` underflow risk | `Q.jk_cond` | `engine/sem/java_keep.blood:241` |
| KEEP-M3 | Med | Missing `q.tired` check | `Q.jk_cond` | `engine/sem/java_keep.blood:237` |
| KEEP-M4 | Med | Inner `lam` index leak | `Q.jk_cond`, `Q.jk_use` | `engine/sem/java_keep.blood:238, 304` |
| KEEP-M5 | Med | Unchecked `q.going == 0` | `Q.jk_ty`, `Q.jk_binds`, `Q.jk_hit`, `Q.jk_holds` | `engine/sem/java_keep.blood:319, 385, 407, 458` |
| COV-L1 | Low | Enum scan cleanup | `Q.jp_covers` | `engine/sem/java_cover.blood:153` |
| COV-L2 | Low | Defensive empty guard | `Q.jp_permits` | `engine/sem/java_cover.blood:51` |
| KEEP-L1 | Low | Dead code | `jd_key` | `engine/sem/java_keep.blood:103` |
| KEEP-L2 | Low | Dead branch | `JKept.clear` | `engine/sem/java_keep.blood:125` |
| KEEP-L3 | Low | Duplication | `Q.jk_put_ty`, `Q.jk_put_own`, `Q.jk_ty`/`jk_binds`/`jk_hit` | `engine/sem/java_keep.blood:326, 334-373, 392, 414` |

---

## Part A: `engine/sem/java_cover.blood`

### High Severity

#### COV-H1: `words` is an unscoped `Set<u32>` of bare constant names (breaks sealed switches over enums)
- **Functions & lines**: `Q.jc_full` (`engine/sem/java_cover.blood:253, 270-280`), `Q.jp_covers` (`engine/sem/java_cover.blood:151-155`).
- **JLS**: §14.11.1 (qualified and unqualified enum constant labels), §14.11.1.1 (exhaustive switch blocks).
- **Reproducer**:
  ```java
  sealed interface S permits E1, E2 {}
  enum E1 implements S { A, B }
  enum E2 implements S { A, B }

  int f(S s) {
      return switch (s) {
          case E1.A -> 1;
          case E1.B -> 2;
          case E2.A -> 3;
      };
  }
  ```
- **Expected**: Compile-time error (`not-exhaustive`): `E2.B` is not covered. Also unqualified `case A -> 1;` on selector type `S` is illegal and must not cover `E1.A` or `E2.A`.
- **Actual**: Commit `8d0f035f` only validates `J_FIELD` when `on` itself is `K_ENUM`. Here `on` is `S` (`K_INTERFACE`), so line 278 unconditionally inserts the simple name hash `h` (`"A"`, `"B"`) into `words`. When `jp_covers` recurses into `E2`, both `"A"` and `"B"` are present in `words`, falsely returning `FULL_YES`. Similarly, `case OtherEnum.A` or unqualified `case A` on `S` falsely covers `E1.A`.
- **Minimal fix**: Store qualified enum constants in a `Set<(Ref, u32)>` (or separate `enum_words` set keyed by `(declaring_enum_Ref, const_hash)` populated from `q.java_ref(cx, en.t.to_u64())` whenever `en.k == J_FIELD` resolves to a `K_VARIANT`). Only allow unqualified `J_NAME` entries when `on.k == TY_INST && q.w.x.sym(on.r).kind == K_ENUM` (attributed to `on.r`). In `jp_covers:153`, check membership against `(t.r, z.h)`.

#### COV-H2: Outer switch `words` leaks into record-component exhaustiveness
- **Function & line**: `Q.jp_covers` (`engine/sem/java_cover.blood:180`).
- **JLS**: §14.11.1.1, §14.30.3.
- **Reproducer**:
  ```java
  enum E { A, B }
  record R(E e) {}

  int f(R r) {
      return switch (r) {
          case A -> 1;           // invalid constant on R
          case R(E e) when false -> 2; // or any incomplete record pattern
      };
  }
  ```
  (Likewise for `record RB(Boolean b) {}` with stray `case true` / `case false` labels on the outer switch.)
- **Expected**: Record components can only be covered by nested patterns in `more`, never by constant/enum/boolean labels from the enclosing switch.
- **Actual**: Line 180 passes the outer `words` straight into `q.jp_covers(ts, more, words, deep + 1)`. When `ts` contains an enum or `Boolean` component at the last column (`rest.len() == 0`), unrelated hashes in `words` falsely satisfy the component.
- **Minimal fix**: Pass `Set.new()` instead of `words` on line 180.

#### COV-H3: `PT_TYPE` erases non-array type arguments and `PT_RECORD` ignores pattern type arguments
- **Function & lines**: `Q.jp_covers` (`engine/sem/java_cover.blood:91-96, 169-175`).
- **JLS**: §14.11.1.1, §14.30.1, §14.30.3.
- **Reproducer**:
  ```java
  sealed interface I<T> permits A, B {}
  final class A<T> implements I<T> {}
  final class B<T> implements I<T> {}
  record Box<T>(T x) {}

  int f(I<? extends Number> i) {
      return switch (i) {
          case A<Number> a -> 1; // NOT unconditional for A<? extends Number>
          case B<?> b -> 2;
      };
  }

  int g(Box<Object> b) {
      return switch (b) {
          case Box<String>(var s) -> 1; // NOT exhaustive for Box<Object>
      };
  }
  ```
- **Expected**: `A<Number>` must not cover `A<? extends Number>` (or `A<String>`); `Box<String>(var s)` must not cover `Box<Object>` (or `Box<?>`); a parameterized `PT_TYPE` specializing a record column at line 174 must not match incompatible type arguments.
- **Actual**: Line 92 builds `plain` with `args: []` for all non-array `PT_TYPE` patterns, so `q.java_goes(A, A<? extends Number>)` returns `FITS`. Line 170 checks only `p.ty.r != t.r`, ignoring `p.ty.args`. Line 174 checks only `q.java_is_sub(t.r, p.ty.r)`, ignoring `p.ty.args`.
- **Minimal fix**: Only erase `p.ty` when it is raw or when its type arguments unconditionally contain `t`'s type arguments (i.e., check `q.java_goes(p.ty, t)` directly when `p.ty.args.len() > 0`). In lines 170 and 174, also reject when `p.ty.args.len() > 0` and `q.java_goes(p.ty, t) != FITS` (treating `UNSURE` as `who = true`).

#### COV-H4: `java_plain` turns `? super T` record component into `T` instead of `Object`
- **Function & line**: `Q.jp_covers` (`engine/sem/java_cover.blood:162`).
- **JLS**: §4.5.1, §14.11.1.1, §14.30.3.
- **Reproducer**:
  ```java
  record Box<T>(T value) {}

  int f(Box<? super Number> b) {
      return switch (b) {
          case Box(Number n) -> 1;
      };
  }
  ```
- **Expected**: Compile-time error (`not-exhaustive`): the component type of `Box<? super Number>` is `Object` (it may hold a `String`), so `Number n` does not cover it.
- **Actual**: `java_subst(u, own, t.args)` yields `Number` with `w == W_SUPER`. Calling `java_plain(...)` clears `w` to `0`, producing `Number` instead of `Object`, so `jp_covers` returns `FULL_YES`. (By contrast, `Q.jc_recpat` at `engine/sem/java_check.blood:861` correctly uses `q.java_value(...)`.)
- **Minimal fix**: Replace `java_plain(java_subst(u, own, t.args))` on line 162 with `q.java_value(java_subst(u, own, t.args))`.

#### COV-H5: `jp_subs` treats subtype's own type parameters as rigid variables when inside that subtype
- **Function & lines**: `Q.jp_subs` (`engine/sem/java_cover.blood:217-221, 229-236`); helper `Q.java_inside` (`engine/sem/java_over.blood:1146-1154`) via `Q.java_same_in` (`engine/sem/java_ex.blood:754-757`).
- **JLS**: §14.11.1.1.
- **Reproducer**:
  ```java
  sealed interface I<X> permits Box, Other {}
  final class Other implements I<java.util.List<String>> {}
  final class Box<T> implements I<java.util.List<T>> {
      int f(I<java.util.List<String>> i) {
          return switch (i) {
              case Other o -> 1;
          };
      }
  }
  ```
  The same failure occurs for F-bounded subtypes such as `final class C<T extends Comparable<T>> implements I<T>` when switching inside `C` on `I<Integer>` (line 219) or `I<? super Integer>` (line 233).
- **Expected**: Compile-time error (`not-exhaustive`): `Box<String>` implements `I<List<String>>` and is not covered.
- **Actual**: Because `q.at_sym` is inside `Box`, `q.java_inside(Box)` is `true`. `java_same(List<T>, List<String>)` calls `java_same(T, String)` which returns `MISFIT`. `jp_subs` sets `apart = true`, drops `Box` from the permitted subtypes, and falsely reports `FULL_YES`.
- **Minimal fix**: Do not pass uninstantiated type variables of subtype `s` into rigid `java_same`/`java_goes` checks. Either replace `s`'s own `TY_VAR` occurrences with wildcards/unknowns before testing apartness (returning `UNSURE`/not-apart when a `TY_VAR` of `s` is involved), or temporarily ensure `s`'s variables are treated as existential/open during `jp_subs`.

#### COV-H6: `jp_subs` drops permitted subtypes on same-name type ambiguity
- **Function & line**: `Q.jp_subs` (`engine/sem/java_cover.blood:217`).
- **JLS**: §14.11.1.1.
- **Reproducer**: Two same-named types in different source trees where `ua.r != ta.r` and `q.same_name(ua.r, ta.r)` is `true`, so `q.java_same(ua, ta)` returns `UNSURE`.
- **Expected**: Subtype must not be excluded when type equality is `UNSURE`; switch should not be falsely reported exhaustive.
- **Actual**: Line 217 evaluates `ua.r != ta.r || q.java_same(ua, ta) == MISFIT`. Because `ua.r != ta.r` is checked first with `||`, it short-circuits to `apart = true` even when `java_same` returns `UNSURE`.
- **Minimal fix**: Remove `ua.r != ta.r ||` and rely on `q.java_same(ua, ta) == MISFIT`.

### Medium Severity

#### COV-M1: Unbound type parameters of permitted subtypes become `Ty {}` instead of raw/erased
- **Function & lines**: `Q.jp_subs` (`engine/sem/java_cover.blood:239-245`).
- **JLS**: §4.8, §14.11.1.1.
- **Reproducer**:
  ```java
  sealed interface I<T> permits Sub {}
  record Sub<T>(T x) implements I<T> {}

  int f(I i) { // raw I
      return switch (i) {
          case Sub(var x) -> 1;
      };
  }
  ```
  Also affects non-generic sealed types permitting a generic subtype (`sealed interface I permits Box {} record Box<T>(T x) implements I {}` with `case Box(Object o) -> 1;`).
- **Expected**: `FULL_YES` (exhaustive).
- **Actual**: `v` stays `Ty {}`, so `out` pushes `Sub<UNKNOWN>` (`args.len() == 1`). `jp_covers:162` sees `t.args.len() > 0`, skips `q.java_erased(u)`, substitutes `T -> Ty {}`, and line 82 returns `FULL_WHO`. In addition, line 242 matches `u.args[i].name == x.name` without checking `u.args[i].r == s`, and ignores nested occurrences (e.g., `I<List<T>>`).
- **Minimal fix**: When `t.args.len() == 0` (raw selector) or any parameter of `s` cannot be resolved from `u`, either leave `given` empty (so `Sub` is treated as raw and `java_erased` runs) or populate unbound parameters with their upper bound / `?` wildcard, and check `u.args[i].r == s` on line 242.

#### COV-M2: Incomplete apartness checks for wildcard duplicate vars and `TY_VAR` scrutinee arguments
- **Function & lines**: `Q.jp_subs` (`engine/sem/java_cover.blood:212-236`).
- **JLS**: §14.11.1.1.
- **Reproducer**:
  ```java
  sealed interface I<A, B> permits Same, Other {}
  final class Same<T> implements I<T, T> {}
  final class Other<A, B> implements I<A, B> {}

  int f(I<String, ? extends Integer> i) {
      return switch (i) {
          case Other<?, ?> o -> 1;
      };
  }
  ```
  And `<X extends String> int g(I2<X> i)` where `sealed interface I2<T> permits NumBox, StrBox` and `final class NumBox<T extends Number> implements I2<T>`.
- **Expected**: `Same` is ruled out for `I<String, ? extends Integer>`; `NumBox` is ruled out for `I2<X>` (`X extends String`).
- **Actual**: Line 214 only checks duplicate `TY_VAR`s when both `t.args[j].w == 0` and `ta.w == 0`. Line 218 requires `ta.k == TY_INST`, skipping `ta.k == TY_VAR`. Both leave unreachable subtypes in `out`, producing false `not-exhaustive` errors.
- **Minimal fix**: Generalize duplicate-variable checking across `W_EXTENDS`/`W_SUPER` and check `ta`'s upper bounds when `ta.k == TY_VAR`.

#### COV-M3: `jp_permits` does not set/restore `q.at_file` and `q.at_sym`
- **Function & lines**: `Q.jp_permits` (`engine/sem/java_cover.blood:41-62`).
- **JLS**: §6.6, §8.1.6, §14.11.1.1.
- **Reproducer**: Switch in package `b` over a `public sealed interface S permits S.Inner` (or a package-private inherited member type in package `a`).
- **Expected**: `permits` names resolve in `r`'s declaration context (`r.file`, `r.sym`).
- **Actual**: `q.java_type_at(cx, s, i)` runs with the caller's `q.at_file` and `q.at_sym`. Visibility checks in `Q.java_member_in` (`engine/sem/java.blood:1123`) and `name_memo` keying (`engine/sem/java.blood:1675`) use `q.at_file`/`q.at_sym`, so valid permitted subtypes can fail to resolve (returning `.None` -> `FULL_WHO`). Also, line 55 splits on every `COMMA` without skipping `<...>` angle brackets (unlike `jd_permits` in `engine/sem/java_decl.blood:110`).
- **Minimal fix**: Save/restore `q.at_file` and `q.at_sym` around the loop in `jp_permits`, setting `q.at_file = r.file; q.at_sym = r.sym`. Optionally reuse `past_angles` when skipping tokens.

#### COV-M4: Early `FULL_WHO` returns hide definitive `FULL_NO` / `FULL_YES` outcomes
- **Function & lines**: `Q.jp_covers` (`engine/sem/java_cover.blood:113, 122, 131, 139, 191`).
- **JLS**: §14.11.1.1.
- **Reproducer**:
  - Sealed type with `subs = [UnknownSub, MissingSub]` where `UnknownSub` yields `FULL_WHO` and `MissingSub` has no matching case (`FULL_NO`).
  - Type variable `T extends A & B` where `A` yields `FULL_WHO` and sealed `B` is fully covered (`FULL_YES`).
- **Expected**: Return `FULL_NO` if any permitted subtype is definitively uncovered; return `FULL_YES` if any bound of `T` is definitively covered.
- **Actual**: Line 191 returns `FULL_WHO` immediately without inspecting remaining subtypes. Line 113 returns `FULL_WHO` immediately without checking remaining bounds. Line 122 returns `FULL_WHO` instead of `continue`ing to the next bound when `jp_subs(b)` returns `.None`.
- **Minimal fix**: Track a `saw_who` flag and continue the loop in lines 109-114, 117-143, and 186-192, returning `FULL_WHO` only if no definitive `FULL_YES` (for bounds) or `FULL_NO` (for subtypes) is found.

#### COV-M5: Top-level selector boxing mismatches primitive pattern checks
- **Functions & lines**: `Q.jc_full` (`engine/sem/java_cover.blood:285`), `Q.jp_covers` (`engine/sem/java_cover.blood:95`).
- **JLS**: §14.11.1, §14.30.3.
- **Reproducer**:
  ```java
  int f(int x) {
      return switch (x) {
          case Integer i -> 1; // invalid in Java 21 (primitive selector with pattern)
      };
  }
  ```
- **Expected**: In Java 21, primitive selector types cannot have pattern labels (and in Java 23+ preview, `case int i` covers `int`).
- **Actual**: `jc_full:285` boxes `on` (`int` -> `Integer`). Combined with `java_check.blood:2695` skipping `java_casts` only when both types are primitive, `case Integer i` / `case Object o` on `int` is treated as valid and `FULL_YES`, while `case int i` fails line 95 (`!t.is_b("int")` because `t` is `Integer`) and yields `FULL_NO`.
- **Minimal fix**: Preserve the selector's primitive vs reference nature when checking pattern applicability in `java_check.blood:2695` (for Java 21), and decide explicitly whether `jc_full:285` should keep `on` unboxed for `PT_TYPE` matching.

### Low Severity

#### COV-L1: Full-file symbol scan for enum constants
- **Function & line**: `Q.jp_covers` (`engine/sem/java_cover.blood:153`).
- **Issue**: Iterates over all symbols in `f.syms` instead of starting at `t.r.sym + 1` and breaking at `z.start >= ey.end` (as `Q.jp_parts` does at line 34 and `java_check.blood:2739-2741` does).
- **Minimal fix**: Bound the scan to `[t.r.sym + 1, ...)` stopping at `ey.end`.

#### COV-L2: Implicit EOF assumption in `jp_permits`
- **Function & line**: `Q.jp_permits` (`engine/sem/java_cover.blood:51`).
- **Issue**: `let n = toks.len() - 1` relies on `lex(.Java, ...)` always appending an EOF token; if `toks` were ever empty it would underflow.
- **Minimal fix**: Guard `if toks.len() == 0 { return .None }` before subtracting 1.

---

## Part B: Coupled Dominance & Enhanced-Switch Bugs (`engine/sem/java_check.blood`)

Pattern dominance and enhanced-switch classification are implemented in `engine/sem/java_check.blood` alongside `java_cover.blood` and are included here because they share the JLS §14.11.1 / §14.30 contract.

### High Severity

#### DOM-H1: `when true` guard not treated as unguarded for dominance
- **Function & lines**: `Q.jc_switch` (`engine/sem/java_check.blood:2705, 2716`).
- **JLS**: §14.11.1 (a case label with a constant-`true` guard is unguarded).
- **Reproducer**:
  ```java
  int f(Object o) {
      return switch (o) {
          case String s when true -> 1;
          case String s -> 2; // dominated!
          default -> 3;
      };
  }
  ```
- **Expected**: `dominated-label` error on `case String s -> 2;`. (`Q.jc_full:258-261` already treats `when true` as unguarded for exhaustiveness.)
- **Actual**: Lines 2705 and 2716 check `k.f & JF_GUARD == 0`, so `when true` labels are never added to `seen_pats` / `seen_rec_uncond`.
- **Minimal fix**: Compute `let unguarded = k.f & JF_GUARD == 0 || (guard_val.k == V_BOOL && guard_val.v != 0)` (sharing the guard constant evaluation with line 2804) and use `unguarded` at lines 2705 and 2716.

#### DOM-H2: Unconditional record pattern not checked against `default`, enum, or constant labels
- **Function & lines**: `Q.jc_switch` (`engine/sem/java_check.blood:2664-2672, 2722-2730, 2753-2761`).
- **JLS**: §14.11.1, §14.30.3.
- **Reproducer**:
  ```java
  record R(int x) {}

  int f(R r) {
      return switch (r) {
          case R(var x) -> 1;
          default -> 2; // error: unconditional pattern dominates default
      };
  }
  ```
- **Expected**: `dominated-label` error on `default`.
- **Actual**: Lines 2664, 2722, and 2753 only inspect `seen_pats`, never `seen_rec_uncond`.
- **Minimal fix**: Also check whether any `Ref` in `seen_rec_uncond` satisfies `bx.k == TY_INST && q.java_is_sub(bx.r, rec_r)`.

#### DOM-H3: Nested and non-unconditional record pattern dominance missed
- **Functions & lines**: `Q.jc_recpat` (`engine/sem/java_check.blood:864-866`), `Q.jc_switch` (`engine/sem/java_check.blood:2708, 2716`).
- **JLS**: §14.11.1, §14.30.3.
- **Reproducer**:
  ```java
  record Box<T>(T x) {}

  int f(Box<Box<String>> b) {
      return switch (b) {
          case Box(Box(var x)) -> 1;
          case Box(var inner) -> 2; // dominated!
      };
  }

  int g(Box<Object> b) {
      return switch (b) {
          case Box(Number n) -> 1;
          case Box(Integer i) -> 2; // dominated!
          default -> 3;
      };
  }
  ```
- **Expected**: `dominated-label` errors on the second case in both switches.
- **Actual**: `jc_recpat:866` unconditionally sets `all_uncond = false` for any nested `J_RECPAT`. And `seen_rec_uncond` is a `Set<Ref>`, so non-unconditional record patterns are never recorded or compared component-wise.
- **Minimal fix**: In `jc_recpat:865`, combine `if !q.jc_recpat(cx, mut c, pk, ct, depth + 1) { all_uncond = false }` (checking that the nested pattern's type is unconditional at `ct`). Store preceding unguarded `JPt` patterns (reusing `java_cover.blood`'s representation) and implement recursive `jp_dominates(prev, cur)` per JLS §14.30.3.

#### DOM-H4: Unconditional pattern after `default` or `case null, default` not rejected
- **Function & lines**: `Q.jc_switch` (`engine/sem/java_check.blood:2664-2672`).
- **JLS**: §14.11.1.
- **Reproducer**:
  ```java
  int f(Object o) {
      return switch (o) {
          default -> 1;
          case Object x -> 2; // error: default and unconditional pattern in same switch
      };
  }
  ```
- **Expected**: `dominated-label` error even when `default` precedes the unconditional pattern.
- **Actual**: The check runs only when encountering the `default` label, when `seen_pats` does not yet contain `case Object x`.
- **Minimal fix**: After processing the switch labels (or when checking an unconditional pattern with `defaults > 0`), report the conflict if any unconditional pattern coexists with a `default` label.

#### DOM-H5: Enhanced switch statement check misses array and type-variable selectors
- **Function & line**: `Q.jc_switch` (`engine/sem/java_check.blood:2820`).
- **JLS**: §14.11.2.
- **Reproducer**:
  ```java
  void f(String[] a) {
      switch (a) {}
  }

  <T> void g(T t) {
      switch (t) {}
  }
  ```
- **Expected**: Compile-time error (`not-exhaustive`): switch statements over array or type-variable types are enhanced switch statements and must be exhaustive.
- **Actual**: Line 2820 requires `on.k == TY_INST`, leaving `fresh = false` for `array` (`TY_BUILTIN`) and `TY_VAR`.
- **Minimal fix**: Change line 2820 to treat `r == 99 && (on.is_b("array") || on.k == TY_VAR || (on.k == TY_INST && !q.is_java(on, JV_STRING) && q.w.x.sym(on.r).kind != K_ENUM))` as `fresh = true`.

---

## Part C: `engine/sem/java_keep.blood` and Coupled Callers

### High Severity

#### KEEP-H1: Depth-bounded cache entries returned even when `Q.jk_holds(lim)` returns `false`
- **Functions & lines**: `Q.range_ty` (`engine/sem/java.blood:4344`), `Q.java_ref_absent` (`engine/sem/java.blood:4542`), `Q.java_ref` (`engine/sem/java.blood:4565`), `Q.local_ty` (`engine/sem/scope.blood:350`).
- **Expected**: An entry stored with a finite nesting/depth bound `lim > 0` (from `Q.jk_free`) must only be reused when `q.jk_holds(lim)` returns `true`. When `q.jk_holds(lim)` returns `false`, the lookup must miss and recompute.
- **Actual**:
  - `range_ty` (`java.blood:4344`): `if q.jk_holds(lim) { q.at_file = cx.file; q.at_sym = sym } else if q.lam_given.len() > 0 { return .None } else { q.dep.lam_gone |= lam }` still returns the cached type when `q.jk_holds(lim)` is `false` and `q.lam_given.len() == 0` — without updating `q.dep.nest_hi`/`deep_hi` and without restoring `q.at_file`/`q.at_sym`. When `lim == 0`, it also ignores `q.busy.len() == 0`, `q.nesting`, `q.depth`, and `q.argc != NONE`.
  - `java_ref_absent` / `java_ref` (`java.blood:4542, 4565`): `if q.jk_holds(lim0) || read_cache` bypasses `lim0` when `q.lam_given.len() == 0 && q.busy.len() == 0 && q.shared == 0`, even when `q.nesting` or `q.depth` exceeds `lim0`.
  - `local_ty` (`scope.blood:350`): `if q.jk_holds(lim) || java_cache` has the same `lim` bypass.
- **Minimal fix**: Only take the fallback `read_cache`/`java_cache` branch when `lim == 0` (and enforce the same `busy`/`nesting`/`depth`/`argc` preconditions in `range_ty` for `lim == 0`). When `lim > 0`, require `q.jk_holds(lim) == true`.

#### KEEP-H2: `Q.jk_free` leaves `loose`, `shared`, and `at_file` guards to callers; four callers omit them
- **Functions & lines**: `Q.jk_free` (`engine/sem/java_keep.blood:444-451`); `Q.expr` (`engine/sem/expr.blood:45`); `Q.java_range` (`engine/sem/java.blood:4329`); `Q.java_ref` (`engine/sem/java.blood:4587`); `Q.local_ty` (`engine/sem/scope.blood:350, 371`).
- **Expected**: Results that set `q.loose = true` (from `java.blood:4001`), incremented `q.shared` (from `java_over.blood:640, 1620`), or ended in a different `q.at_file` must not be stored as context-free (`lim > 0`) entries, because `jk_holds` does not restore `q.loose` or `q.shared`.
- **Actual**: `Q.java_binds` (`java.blood:2543`) and `Q.java_target` (`java.blood:3770`) check `!q.doubt && !q.loose && q.shared == fr.shared && q.at_file == cx.file`, but:
  - `expr.blood:45` and `java.blood:4329` omit `!q.loose`, `q.shared == f.shared`, and `q.at_file == cx.file`.
  - `scope.blood:371` omits `!q.loose`, `q.shared == f.shared`, and `q.at_file == cx.file` (and `scope.blood:350` fails to restore `q.at_file`/`q.at_sym` on hit).
  - `java.blood:4587` omits `!q.loose`.
  As a result, loose or ambiguous answers get stored with `lim > 0` and served back with `q.loose == false` and `q.shared` unchanged, poisoning `java_binds`, `java_target`, `java_attr.blood:186`, `java_fx.blood`, and `java_throw.blood`.
- **Minimal fix**: Either move `!q.loose && q.shared == f.shared` directly into `Q.jk_free(f)` (and add `&& q.at_file == cx.file` in callers that hardcode `q.at_file = cx.file` on hit), or add the missing guards at all four caller sites plus `q.at_file`/`q.at_sym` restoration in `scope.blood:350`.

#### KEEP-H3: `Q.java_line` resets `q.depth = 0` without saving/restoring `q.dep`
- **Function & lines**: `Q.java_line` (`engine/sem/java.blood:768-850`).
- **Expected**: Any helper that resets `q.depth` (changing the reference origin for `Q.below`) must save, reset, and restore `q.dep` so `deep_lo`/`deep_hi` measured against `q.depth = 0` do not corrupt the caller's `q.dep`.
- **Actual**: `java_line` sets `q.depth = 0` at line 776 and restores it at line 847, but never saves/resets/restores `q.dep` (unlike `Q.java_name` at `java.blood:1677-1687` and `Q.java_sets` at `java_over.blood:2281-2304`). Any `q.below(n)` called while computing a class hierarchy records a bound relative to `depth = 0` into the caller's frame (where `q.depth` may be non-zero), invalidating `jk_fits` and `jk_free` depth arithmetic.
- **Minimal fix**: Save `let out = q.dep; q.dep = JDep { base: q.busy.len().to_u32() }` before line 776 and restore `q.dep = out` (without joining `deep_lo`/`deep_hi` from the reset depth) before returning at line 850. Note: `q.dep` should also be guarded if `q.over(60)` fires at line 768 (which returns an empty unfinished `Line` before `q.nesting += 1`).

#### KEEP-H4: `Q.expr` promotes context-dependent `jk_ty` hits into `q.ranges` with `lim = 0`
- **Function & line**: `Q.expr` (`engine/sem/expr.blood:41`).
- **Expected**: A `jk_ty` cache hit that depended on `Q.busy`, `Q.nesting`, `Q.depth`, or `Q.lam_given` must not be copied into `q.ranges` as an unconditional `lim = 0` entry.
- **Actual**: Line 41 does `if q.jk_ty(cx, JW_EXPR, a, b) is .Some(t) { q.keep_range(cx, a, b, t, q.missed); return t }`. `Q.keep_range` (`java.blood:4362-4365`) checks `busy.len() == 0 && lam_given.len() == 0 && depth <= 20 && nesting <= 10`, but does **not** check `q.dep.plain()` (nor `q.loose` or `q.shared`). If the `jk_ty` hit depended on `nest_hi`/`deep_hi` or an absent `busy` bloom entry, it is promoted into `q.ranges` and later served without those guards.
- **Minimal fix**: Only call `q.keep_range` when `q.dep.plain()` (and `!q.loose && q.shared == 0`), or compute/store `lim` from the reused `JCond` instead of `0`.

### Medium Severity

#### KEEP-M1: `Q.jk_free` packs negative `n` or `m` without clamping
- **Function & lines**: `Q.jk_free` (`engine/sem/java_keep.blood:448-450`).
- **Issue**: If `f.nesting.to_i32() + d.nest_hi < 0` or `f.depth.to_i32() + d.deep_hi < 0` (possible if a caller breaks `nesting`/`depth` symmetry, e.g., via **KEEP-H3**), `((...) * 256 + (...)).to_u32()` wraps negative values to near `u32::MAX`, which `jk_holds` interprets as `255` (unbounded).
- **Minimal fix**: Guard `if n < 0 || m < 0 { return 0 }` before packing.

#### KEEP-M2: `Q.jk_cond` performs unguarded `q.shared - f.shared`
- **Function & line**: `Q.jk_cond` (`engine/sem/java_keep.blood:241`).
- **Issue**: `q.shared - f.shared` assumes `q.shared` is monotonically non-decreasing inside a `jk_begin`..`jk_end` frame. Several entry points reset `q.shared = 0` (`engine/sem/java_attr.blood:102`, `engine/sem/java_throw.blood:40`, `engine/sem/java_fx.blood:358, 370, 772, 1070, 1398`). If any of them is ever reached inside an active frame with `f.shared > 0`, `q.shared - f.shared` underflows `u32`.
- **Minimal fix**: Use saturating subtraction (`if q.shared >= f.shared { q.shared - f.shared } else { 0 }`) or refuse to cache when `q.shared < f.shared`.

#### KEEP-M3: `Q.jk_cond` does not check `q.tired`
- **Function & line**: `Q.jk_cond` (`engine/sem/java_keep.blood:237`).
- **Issue**: `jk_cond` checks `q.fuel == 0` but not `q.tired`. Compare `Q.local_ty` (`engine/sem/scope.blood:378`), which explicitly checks `q.tired == tired`. If `q.tired` is set while `q.fuel > 0`, a degraded result could be cached.
- **Minimal fix**: Save `tired: bool` on `JFrame` and reject caching in `jk_cond` if `q.tired != f.tired` (or `if q.tired`).

#### KEEP-M4: Inner pushed `lam_given` index leaks into enclosing frames
- **Functions & lines**: `Q.jk_cond` (`engine/sem/java_keep.blood:238`), `Q.jk_use` (`engine/sem/java_keep.blood:304`).
- **Issue**: When `f.lam == 0` and an inner block pushes, reads (`q.dep.lam = 0`), and pops `lam_given[0]`, `q.dep.lam < f.lam` (`0 < 0`) is false, so `c.dep.lam = 0` is stored. When `c` is later hit inside an enclosing frame with `f.lam >= 1`, `jk_use` joins `e.lam = 0` into `q.dep.lam`, falsely treating the enclosing frame as dependent on its own unrelated `lam_given[0]`. This is sound (conservative miss) but causes unnecessary cache invalidation.
- **Minimal fix**: In `jk_use`, drop `d.lam` (reset to `NONE`) since `jk_cond:238` guarantees `c` did not depend on any `lam_given` entry from outside `c` itself.

#### KEEP-M5: `jk_ty`, `jk_binds`, `jk_hit`, and `jk_holds` do not check `q.going == 0`
- **Functions & lines**: `Q.jk_ty` (`engine/sem/java_keep.blood:319`), `Q.jk_binds` (`engine/sem/java_keep.blood:385`), `Q.jk_hit` (`engine/sem/java_keep.blood:407`), `Q.jk_holds` (`engine/sem/java_keep.blood:458`).
- **Issue**: Lines 11-12 document that `q.going` is always `0` when `cx.doc` is `true`, and `jk_begin:210` enforces `q.going == 0`, but lookup functions omit the check.
- **Minimal fix**: Add `q.going != 0` to the early-return condition in `jk_ty`, `jk_binds`, `jk_hit`, and `jk_holds` to enforce the documented invariant symmetrically.

### Low Severity

#### KEEP-L1: Dead helper `jd_key`
- **Function & line**: `jd_key` (`engine/sem/java_keep.blood:103`).
- **Issue**: Defined as `@inline priv fn jd_key(x: u64) -> u32` and never referenced anywhere in the repository.
- **Minimal fix**: Remove it.

#### KEEP-L2: Unreachable high-water branch in `JKept.clear`
- **Function & line**: `JKept.clear` (`engine/sem/java_keep.blood:125`).
- **Issue**: `if k.ty_c.len() + k.hit_c.len() > 4 * JK_MOST` checks `> 2000`, while `jk_put_ty`, `jk_put_own`, and `jk_put_hit` already clear at `>= JK_FULL` (`1500`).
- **Minimal fix**: Lower the threshold (e.g., `> 2 * JK_MOST`) or remove the dead branch.

#### KEEP-L3: Duplicated put helpers and redundant `at_sym` check
- **Functions & lines**: `Q.jk_put_ty` (`engine/sem/java_keep.blood:334-352`), `Q.jk_put_own` (`engine/sem/java_keep.blood:355-373`), `Q.jk_ty` (`:326`), `Q.jk_binds` (`:392`), `Q.jk_hit` (`:414`).
- **Issue**: `jk_put_ty` and `jk_put_own` are nearly identical (differing only in `t.clone()` vs `move t`), and the three lookup loops check `at_sym == q.at_sym` right before `jk_fits` repeats the same check on line 268.
- **Minimal fix**: Have `jk_put_ty` delegate to `jk_put_own` with `t.clone()`. Keep the fast-path `at_sym` check only if profiling justifies it.
