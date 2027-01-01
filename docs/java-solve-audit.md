# `engine/sem/java_solve.blood` Audit

Audit of `engine/sem/java_solve.blood` (659 lines) for real bugs (mis-inference, cache poisoning, wrong JLS semantics) and unnecessary bailouts that leak `Ty {}` (`JT_UNK`). Cross-referenced against `engine/sem/java_attr.blood`, `engine/sem/java_infer.blood`, `engine/sem/java.blood`, `engine/sem/java_ex.blood`, `engine/sem/java_over.blood`, `engine/sem/java_throw.blood`, `engine/sem/scope.blood`, and the upstream `JT_UNK` refusal audit (`docs/gen-jt-unk-audit.md` in `redeye`).

- **Base commit (`langserve`)**: `6bcdb06d`
- **Branch**: `fix/3e-ls-java-solve-audit`
- **Scope**: Documentation-only audit (zero edits to existing files; no compiler/tool invocations).
- **Specs referenced**: JLS 4.3.2, 4.5.1, 4.6, 4.8, 4.9, 4.10.2, 4.10.3, 4.10.4, 5.1.10, 5.2, 8.1.5, 8.4.8, 9.4.1, 15.9.2, 15.12.1, 15.12.2.4, 15.12.2.6, 18.1.3, 18.2.2, 18.2.3, 18.4, 18.5.2.1, 18.5.2.2, 18.5.2.6.

---

## Summary Table

| ID | Category | Location (`engine/sem/java_solve.blood`) | Issue | Impact |
|---|---|---|---|---|
| F1 | Cache poisoning | `ja_gives_ty:47,53`, `ja_passed_ty:612,618` | `a.solved.insert` does not guard on `a.inf.busy.len() == 0`, `q.missed`, `q.fuel`, or `q.doubt` | High — permanently caches transient `Ty {}` (`JT_UNK`) |
| F2 | Bug / stale state | `ja_gives:82`, `ja_place:489`, `ja_passed_in:658` | `q.java_inside(own)` reads `q.at_file`/`q.at_sym`, which `ja_enter` does not set and `ex_find` skips on cache hit | High — spurious `Ty {}` or leaked class type var |
| F3 | Bug / wrong match | `ja_resolve:539` (via `ja_resolve_whole:560`) | `throws` check matches `t.ptr == i` without verifying `t.r == m` | Medium — false `Ty {}` when enclosing class type param shares index `i` |
| F4 | Bug / mis-inference | `ja_gives:78`, `ja_gives_as:174`, `ja_no_args_in:145` | Missing `S_STATIC` checks (JLS 4.8, 9.4.1) | Medium — mis-erases static generic methods on raw receivers; treats static interface methods as inherited |
| F5 | Bug / mis-inference + bailout | `ja_gives:81-82`, `ja_from_args:336`, `ja_passed_in:644` | Raw receiver (`plain == false`, `h.args.len() == 0`) neither erases `own`-dependent returns nor erases generic methods (JLS 4.8) | High — leaks `Ty {}` or mis-infers parameterized return |
| F6 | Bug / wrong type | `ja_gives:81-82` | Top-level `W_EXTENDS` / `W_SUPER` from `java_subst` bypasses `java_has_lower` | Medium — returns wildcard type (e.g. `? super String`) as expression type |
| F7 | Bug / mis-inference | `ja_place:480-481` | Picks `bs.eq[0]` without checking agreement across `bs.eq` (or `sure`/`asked`) | Medium — wrong target type on conflicting equality bounds |
| F8 | Bug / missed phase | `ja_from_args:328` | Does not unwrap `seen[at].arg(0)` for varargs before `ja_needs` (unlike line 331) | Medium — skips JLS 18.5.2.2 early lambda pass in varargs position |
| F9 | Bug / unsound guess | `ja_from_args:316`, `ja_place:446` | Calls `ja_spread` (defaults `.None` to `true`) instead of `ja_spreads` | Medium — guesses varargs wrapping when last arg type is uncertain |
| B1 | Bailout (`JT_UNK`) | `JA_SOLVING:42`, `ja_gives_ty:48`, `ja_passed_ty:613` | Single shared `a.solving` cap of `6` across `ja_gives_ty`, `ja_passed_ty`, and `ja_lam` | High — truncates valid 3–6 deep generic/lambda chains |
| B2 | Bailout (`JT_UNK`) | `ja_solve_whole:194-205` | Rejects F-bounded/dependent bounds, failed `ja_tie`, and unrelated unknown bounds before checking `ja_from_args` | High — breaks `Comparable<T>`, `Enum<T>`, `<T, U extends List<T>>` |
| B3 | Bailout (`JT_UNK`) | `ja_resolve_whole:555-559` | Refuses distinct `bs.low` entries without subtype/LUB check | High — breaks `List.of(sub, base)`, `Arrays.asList(a, b)`, etc. |
| B4 | Bailout (`JT_UNK`) | `ja_resolve:532` | Checks `acc.k != TY_INST` instead of `!acc.known()` | Medium — drops valid array and intersection LUBs |
| B5 | Bailout (`JT_UNK`) | `ja_resolve:543-550`, `ja_resolve_whole:561-568` | No intersection GLB handling when upper bounds are incomparable | Medium — fails `<T extends Number>` with target `Comparable` |
| B6 | Bailout (`JT_UNK`) | `ja_below:384,390` | Rejects `TY_VAR` arg types, nested `TY_INST`, `array` inside type arg, and matching `? extends`/`? super` wildcards | High — common collection/generic calls fail |
| B7 | Bailout (`JT_UNK`) | `ja_from_target:415`, `ja_match:256,262` | Rejects `T[]` return vs `String[]` target, wildcard `u.w != 0`, and nested `T[]` | Medium — breaks `<T> T[] empty()` with array target |
| B8 | Bailout (`JT_UNK`) | `ja_place:491` | Rejects any wildcard/unknown in `h.args` even if `to` does not mention it | Medium — breaks `Map<String, ? extends Number>.put(k, v)` |
| B9 | Bailout (`JT_UNK`) | `ja_place:468,473,480` | `ja_only_plain` rejects bare `TY_VAR`; line 480 drops `bs.low` + `bs.up` when `bs.eq` is empty | Medium — loses target typing on nested generic calls |
| B10 | Bailout (`JT_UNK`) | `ja_is_poly:368,370` | No `ja_no_args` fallback; treats raw-receiver generic methods as poly | Low–medium — discards known `getClass()`/0-arg arg types |
| B11 | Bailout (`JT_UNK`) | `ja_gives:68` | Unqualified `getClass()` (`n.f & JF_RECV == 0`) returns `Ty {}` | Low — easily resolved from enclosing class |
| B12 | Bailout (`JT_UNK`) | `ja_solve_whole:206`, `ja_place:439`, `ja_passed_in:634` | Record implicit canonical constructors (`K_RECORD`, `bare == true`) fail arity/callable checks | Low–medium — breaks `new Rec<>("a", x -> ...)` |
| B13 | Bailout (`JT_UNK`) | `ja_solve_whole:184-185`, `ja_diamond_ty:30`, `ja_tie:224,238-243`, `ja_from_lambda:296,300` | Explicit type args, diamond generic ctors, `ja_tie` parens/non-`C::new`, block/non-bare-`TY_VAR` lambdas | Medium — known solver simplifications |
| B14 | Bailout (narrow) | `ja_plain_arg:585-601` | Skips `J_CAST`, `JM_ARRAY_CLONE`, `JM_VALUES`, `JM_VALUEOF` | Low — missed non-castable arg fallbacks |

---

## 1. Real Bugs (Cache Poisoning, Wrong Semantics, Mis-inference)

### F1 — `a.solved` cache poisoning on transient `Ty {}`
- **Location**: `engine/sem/java_solve.blood:47,53` (`Q.ja_gives_ty`) and `engine/sem/java_solve.blood:612,618` (`Q.ja_passed_ty`)
- **Rule**: Internal memoization invariant (compare `Q.ja_lam` at `engine/sem/java_attr.blood:230` and `Q.ja_infer` at `engine/sem/java_infer.blood:1621`, both of which guard cache insertion on `a.inf.busy.len() == 0`).
- **Root cause**:
  ```blood
  let alone = a.solving.len() == 0
  a.solving.push(id)
  let t = q.ja_gives(cx, mut a, id)
  let _ = try a.solving.pop()
  if alone { a.solved.insert(id, t.clone()) }
  ```
  `alone` only checks `a.solving.len() == 0`. It does **not** check `a.inf.busy.len() == 0`, `q.missed`, `q.fuel == 0`, or `q.doubt`.
  When `ja_gives_ty` or `ja_passed_ty` runs while `ja_infer` is active (`a.inf.busy.len() > 0`), any nested call whose `ja_infer` returns `INF_BUSY` (`engine/sem/java_attr.blood:163`) yields `Ty {}`, causing `ja_gives` / `ja_passed_in` to return `Ty {}` and **permanently cache `Ty {}` in `a.solved[id]`**. Similarly, a fuel exhaustion or `q.missed` increment permanently poisons `a.solved[id]` for the rest of the query.
- **Minimal Java repro**:
  ```java
  static <T> T wrap(T x) { return x; }
  static <T> T deep(T x) { return x; }
  void test() {
      // Evaluated while outer ja_infer holds a.inf.busy non-empty (> 8 or cyclic):
      // inner call's ja_gives_ty caches Ty {} in a.solved even after outer inference ends.
      String s = wrap(deep(wrap(deep(wrap(deep(wrap(deep(wrap(deep("ok"))))))))));
  }
  ```
- **Expected vs actual**: Expected `String` once queried outside the busy inference frame; actual permanently returns `Ty {}` (`JT_UNK`) from `a.solved[id]` whenever `q.lam_given.len() == 0`.
- **Minimal fix**: Guard both inserts (`lines 53, 618`) with `if alone && a.inf.busy.len() == 0 && q.missed == missed && q.fuel > 0 && !q.doubt` (capturing `let missed = q.missed` before calling `ja_gives` / `ja_passed_in`). Also avoid inserting `Ty {}` when `q.lam_given.len() > 0` if a wider context could still resolve it.

---

### F2 — Stale `q.at_file` / `q.at_sym` in `q.java_inside(own)`
- **Location**: `engine/sem/java_solve.blood:82` (`Q.ja_gives`), `489` (`Q.ja_place`), `658` (`Q.ja_passed_in`)
- **Rule**: Scoping of enclosing class type parameters (JLS 6.5.5 / 8.1.2).
- **Root cause**: `Q.java_inside(r)` (`engine/sem/java_over.blood:1146-1154`) checks whether `(q.at_file, q.at_sym)` is inside `r`. `Q.ja_enter(cx)` (`engine/sem/java_attr.blood:99-104`) does **not** set `q.at_file` or `q.at_sym`. `Q.ex_find` (`engine/sem/java_throw.blood:36-45`) only calls `q.java_ref(cx, t)` (which sets `q.at_file`/`q.at_sym`) on a cache miss in `c.hits`. On any `c.hits` cache hit, `q.at_file` and `q.at_sym` retain whatever a prior unrelated query left behind (including `NONE` or a different enclosing class in the same file).
- **Minimal Java repro**:
  ```java
  class Box<T> {
      <U> T pick(U ignored) { return null; }
      T inside() {
          // 1st query populates c.hits; later call after q.at_file = NONE hits cache:
          return pick("a");
      }
      static <T2> void outside(Box<T2> b) {
          // If q.at_sym was left pointing inside Box from a prior query and ex_find hits cache,
          // !q.java_inside(Box) falsely returns false and leaks uninstantiated Box.T.
      }
  }
  ```
- **Expected vs actual**:
  - Inside `Box<T>`: expected `T` (in scope); actual returns `Ty {}` (`JT_UNK`) if `q.at_file == NONE` or points outside `Box`.
  - Outside `Box<T>`: expected `Ty {}` (or substituted type); actual can leak raw `Box.T` if `q.at_sym` stayed inside `Box`.
- **Minimal fix**: Before calling `q.java_inside(own)` at lines 82, 489, and 658 (or in a small helper `ja_inside_at(cx, tok_at, own)`), set `q.at_file = cx.file; q.at_sym = q.enclosing(cx.file, tok.at)` (saving/restoring if needed).

---

### F3 — `throws` clause check ignores type-parameter owner `t.r`
- **Location**: `engine/sem/java_solve.blood:539` (`Q.ja_resolve`, also invoked from `Q.ja_resolve_whole:560`)
- **Rule**: JLS 18.1.3 / 18.4 — the `throws` resolution rule applies only to the specific inference variable `α_i` appearing in the method's `throws` clause, not to an unrelated type parameter sharing index `i`.
- **Root cause**:
  ```blood
  for t in ts { if t.k == TY_VAR && t.ptr.to_u64() == i { return Ty {} } }
  ```
  It never checks `t.r == m` (or `of` passed from `ja_solve_whole`). If an enclosing generic class declares type parameter #0 `E extends Exception` and a method throws `E`, solving the method's own type parameter #0 `T` (which is **not** in `throws`) matches `t.ptr == 0` and bails out with `Ty {}`. The same mismatch occurs for a diamond constructor `new Box<>()` if `bare` is false and the constructor declares its own type parameter #0 `E` in `throws E`.
- **Minimal Java repro**:
  ```java
  class Box<E extends Exception> {
      <T> T run() throws E { return null; }
      static void test(Box<RuntimeException> b) {
          String s = b.run(); // T (index 0 on run) != E (index 0 on Box)
      }
  }
  ```
- **Expected vs actual**: Expected `T = String` (from target type `bs.up = [String]`, since `T` is not in `throws`); actual returns `Ty {}` (`JT_UNK`) because `E.ptr == 0 == i`.
- **Minimal fix**: Pass `of` (or check `t.r == m` for method solving) at line 539: `if t.k == TY_VAR && t.r == m && t.ptr.to_u64() == i { return Ty {} }`. Also consider returning `RuntimeException` when `t` truly matches and `RuntimeException` satisfies `declared ∪ bs.up` (per JLS 18.4).

---

### F4 — Missing `S_STATIC` checks on raw receivers and superinterfaces
- **Location**: `engine/sem/java_solve.blood:78` (`Q.ja_gives`), `174` (`Q.ja_gives_as`), `145` (`Q.ja_no_args_in`)
- **Rule**:
  - JLS 4.8: only *non-static* (instance) members of a raw type have their types erased; static members are not erased.
  - JLS 9.4.1: `static` methods declared on a superinterface are **not** inherited by subtypes.
- **Root cause**:
  1. Line 78 (`ja_gives`) and line 174 (`ja_gives_as`) erase `q.java_sig(h.r)` whenever `h.args.len() == 0 && parent.tparams.len > 0` without checking `q.w.x.sym(h.r).flags & S_STATIC == 0`.
  2. Line 145 (`ja_no_args_in`) iterates over `all` (including superinterfaces of `e.r`) with no `S_STATIC` filter for `c != e.r && q.w.x.sym(c).kind == K_INTERFACE`.
- **Minimal Java repro**:
  ```java
  class Box<T> {
      static <U> java.util.List<U> empty() { return java.util.List.of(); }
  }
  interface I { static String tag() { return "i"; } }
  class Sub implements I {
      void f() {
          Box raw = new Box();
          java.util.List<String> xs = raw.empty(); // static generic method: JLS 4.8 does NOT erase
      }
  }
  ```
- **Expected vs actual**:
  - `raw.empty()`: expected `List<String>` (static method, not erased); when resolved via `ja_no_args`, line 78 returns erased raw `List`.
  - `ja_no_args_in` on a subtype of `I`: can treat `I.tag()` as an inherited method of `Sub` (wrong symbol / spurious conflict with a superclass `tag()`).
- **Minimal fix**:
  - Check `y.flags & S_STATIC == 0` at line 78 and `q.w.x.sym(m).flags & S_STATIC == 0` at line 174.
  - In `ja_no_args_in:145`, skip `y.flags & S_STATIC != 0 && c != e.r && q.w.x.sym(c).kind == K_INTERFACE`.

---

### F5 — Raw receiver generic method mismatch on `plain == false` path
- **Location**: `engine/sem/java_solve.blood:81-82` (`Q.ja_gives`), `336` (`Q.ja_from_args`), `644` (`Q.ja_passed_in`)
- **Rule**: JLS 4.8 — the return type and parameter types of a non-static member method of a raw type (including generic methods) are the erasure of their declared types. (Compare `Q.ja_actual` at `engine/sem/java_attr.blood:1079`, which explicitly follows this rule.)
- **Root cause**: When `plain == false` in `ja_gives` and a non-static method of a generic class `own` is invoked on a raw receiver (`h.args.len() == 0 && y.flags & S_STATIC == 0 && q.w.x.sym(own).tparams.len > 0`):
  - If `q.java_sig(h.r)` mentions `own`'s type parameter `T`, `java_subst` yields `Ty {}` and line 82 returns `Ty {}` instead of erasing to `|sig|`.
  - If `q.java_sig(h.r)` does **not** mention `T` (e.g., `<U> List<U> wrap(U u)`), line 82 passes and lines 83–90 **infer** `List<String>` instead of erasing to raw `List`.
  - Similarly, `ja_passed_in:644` substitutes `[]` instead of erasing parameter types on a raw receiver, and `ja_from_args:336` returns `false` on `Ty {}` for any parameter mentioning `own` even if that parameter does not mention `of[i]`.
- **Minimal Java repro**:
  ```java
  class Box<T> {
      <U> T first(U u) { return null; }
      <U> java.util.List<U> wrap(U u) { return java.util.List.of(u); }
  }
  void test(Box raw) {
      Object a = raw.first("x");          // JLS 4.8: Object
      java.util.List b = raw.wrap("x");   // JLS 4.8: raw List
  }
  ```
- **Expected vs actual**: Expected `Object` and raw `List`; actual gives `Ty {}` (`JT_UNK`) for `raw.first("x")` and mis-infers `List<String>` for `raw.wrap("x")`.
- **Minimal fix**: In `ja_gives` before line 81 (and in `ja_passed_in` before line 644), when `h.args.len() == 0 && y.flags & S_STATIC == 0 && q.w.x.sym(own).tparams.len > 0 && !q.java_inside(own)`, return `q.java_erased(q.java_sig(h.r))` (matching line 78 and `ja_actual:1079`).

---

### F6 — Top-level wildcard (`W_EXTENDS` / `W_SUPER`) leaks from `ja_gives`
- **Location**: `engine/sem/java_solve.blood:81-82` (`Q.ja_gives`)
- **Rule**: JLS 5.1.10 / 4.5.1 — a wildcard cannot appear as the top-level type of an expression; capture conversion maps `? extends A` to upper bound `A` and `? super A` to upper bound `Object`.
- **Root cause**: `java_subst(q.java_sig(h.r), own, h.args)` returns `args[0]` directly when the return type is bare `T`. When `h.args[0]` is `W_EXTENDS` or `W_SUPER`, `java_has_lower` (`engine/sem/java_over.blood:1347-1351`) checks only `W_LOWER || W_MIXED`, so `W_EXTENDS` and `W_SUPER` pass line 82 and are returned as a top-level expression type.
- **Minimal Java repro**:
  ```java
  class Box<T> {
      <U> T getOr(U fallback) { return null; }
  }
  void test(Box<? super String> b) {
      Object o = b.getOr("x");
  }
  ```
- **Expected vs actual**: Expected `Object` (or `T`'s upper bound for `? super`, `String` for `? extends`); actual returns `Ty { k: TY_INST, r: String, w: W_SUPER }`.
- **Minimal fix**: After line 82, normalize top-level wildcards via `gives = q.java_value(gives)` (already defined at `engine/sem/java.blood:3410`, or reject `gives.w != 0` when `T` has a non-`Object` declared bound).

---

### F7 — `ja_place:480-481` picks `bs.eq[0]` without checking agreement
- **Location**: `engine/sem/java_solve.blood:480-481` (`Q.ja_place`)
- **Rule**: JLS 18.2.3 / 18.4 — all equality bounds on an inference variable must be consistent (compare `ja_resolve:516` and `ja_resolve_whole:557`, both of which verify every entry matches `bs.eq[0]`).
- **Root cause**:
  ```blood
  if bs.eq.len() == 0 || bs.eq[0].w != 0 || has_unknown(bs.eq[0]) || java_has_lower(bs.eq[0]) { given.push(Ty {}); continue }
  given.push(bs.eq[0].clone())
  ```
  It inspects only `bs.eq[0]`, ignoring conflicting entries in `bs.eq[1..]` (and ignoring `sure` / `asked`).
- **Minimal Java repro**:
  ```java
  static <T> void m(java.util.List<T> a, java.util.List<T> b, T c) {}
  void test(java.util.List<String> ss, java.util.List<Integer> is) {
      // Malformed / overloaded context where arg 1 gives eq=[String], arg 2 gives eq=[Integer]:
      m(ss, is, java.util.Collections.emptyList()); // gives c target String instead of unknown
  }
  ```
- **Expected vs actual**: Expected `Ty {}` (conflicting equality bounds cannot produce a target type); actual uses `bs.eq[0]` (`String`).
- **Minimal fix**: Verify `for t in bs.eq { if q.java_same(t, bs.eq[0]) != FITS { ... } }` before accepting `bs.eq[0]`.

---

### F8 — `ja_from_args:328` misses varargs unwrapping for `ja_needs`
- **Location**: `engine/sem/java_solve.blood:328` (`Q.ja_from_args`)
- **Rule**: JLS 18.5.2.2 (input variables of implicitly typed lambdas in variable-arity position).
- **Root cause**: Line 328 passes `seen[at]` (which is an array `Function<T, R>[]` for a varargs parameter) straight into `q.ja_needs`, whereas line 331 immediately below properly unwraps `if spread && k - from + 1 >= ps.len() { seen[at].arg(0) } else { seen[at].clone() }`. Because `q.java_sam` returns `.None` on an array, `early` stays `false` and the early-lambda pass at line 342 never runs.
- **Minimal Java repro**:
  ```java
  @SafeVarargs
  static <T> void apply(java.util.function.Supplier<T> s, java.util.function.Consumer<T>... cs) {}
  void test() {
      apply(() -> "hi", x -> System.out.println(x.length()));
  }
  ```
- **Expected vs actual**: Expected `early = true` so `() -> "hi"` supplies `T = String` for `x`; actual leaves `early = false`, sets `sure = false`, and fails to infer `T`.
- **Minimal fix**: Factor `let p = if spread && k - from + 1 >= ps.len() { seen[at].arg(0) } else { seen[at].clone() }` once inside the `if skip != NONE` loop and pass `p` to both `ja_needs` (line 328) and `ja_takes` (line 331).

---

### F9 — `ja_from_args:316` and `ja_place:446` guess varargs wrapping via `ja_spread`
- **Location**: `engine/sem/java_solve.blood:316` (`Q.ja_from_args`) and `446` (`Q.ja_place`)
- **Rule**: JLS 15.12.2.4 — variable-arity invocation wraps the last arguments into an array only when the call is not applicable in strict/loose invocation phase (i.e., when the single last argument is not compatible with the array type itself).
- **Root cause**: `Q.ja_spread` (`engine/sem/java_attr.blood:1133`) is `q.ja_spreads(...) ?? true`. When `ja_spreads` returns `.None` because the last argument's type is uncertain, both `ja_from_args:316` and `ja_place:446` silently assume `spread = true`. Compare `Q.jattr_call` (`engine/sem/java_attr.blood:863`), which explicitly refuses to guess on `.None`.
- **Minimal Java repro**:
  ```java
  @SafeVarargs
  static <T> java.util.List<T> ofAll(T... xs) { return java.util.Arrays.asList(xs); }
  static <T> T[] uncertainArr() { return null; }
  void test() {
      // If ja_spreads returns .None for the last arg, ja_place targets `T` instead of unknown,
      // and ja_from_args can infer T = String[] instead of String.
      var r = ofAll(uncertainArr());
  }
  ```
- **Expected vs actual**: Expected bailout (`false` / `Ty {}`) when `ja_spreads` is `.None`; actual assumes `spread = true` and supplies element type `T` instead of `T[]` / unknown.
- **Minimal fix**: Use `let spread = q.w.x.sym(h.r).pmax == 255 && (q.ja_spreads(cx, mut a, n, h, ps) ?? return false)` at line 316, and `match q.ja_spreads(cx, mut a, p, h, ps) { .Some(true) => to = to.arg(0), .Some(false) => {}, .None => return (true, Ty {}) }` at line 446.

---

## 2. Unnecessary Bailouts Leaking `Ty {}` / `JT_UNK`

### B1 — Shared `JA_SOLVING == 6` cap truncates non-cyclic chains
- **Location**: `engine/sem/java_solve.blood:42` (`JA_SOLVING`), `48` (`Q.ja_gives_ty`), `613` (`Q.ja_passed_ty`), and `engine/sem/java_attr.blood:223` (`Q.ja_lam`)
- **Cause**: `a.solving` is a single vector shared across `ja_gives_ty` and `ja_passed_ty`, capped at `6` (and `ja_lam` also stops consulting `jattr_sam` once `a.solving.len() >= 6`). Even a non-cyclic chain of 3 nested generic calls with lambdas (`m1(m2(m3(x -> ...)))`) can push 6 frames (3 `ja_gives_ty` + 3 `ja_passed_ty`) and return `Ty {}` — which then propagates back to the outer `alone` frame and is cached (compounded by F1).
- **Minimal fix**: Raise `JA_SOLVING` (e.g., to `12` or `16` after corpus profiling) and fix F1 so truncated depth-cap returns are never cached permanently.

### B2 — `ja_solve_whole:194-205` bails out on F-bounded / dependent bounds and failed `ja_tie` before `ja_from_args`
- **Location**: `engine/sem/java_solve.blood:194-205`
- **Rule**: JLS 18.4 / 18.5.2.
- **Cause**:
  1. Line 194 returns `Ty {}` for `j == i && has_var(b, of)` (e.g., `<T extends Comparable<T>> T max(Collection<T> c)`, `<T extends Enum<T>>`, `<T, U extends List<T>>`), even when `ja_from_args` directly yields `bs.eq = [String]` or `bs.low = [String]` that never uses `declared`.
  2. Line 194 also returns `Ty {}` if `!b.known()` for an unrelated type parameter `j != i`.
  3. Line 197 returns `Ty {}` for `java_mentions(b, of, i)` whenever `!whole || made`.
  4. Line 205 returns `Ty {}` when `ja_tie` fails (`!tied && bs.eq.len() == 0`) **before** `ja_from_args` runs, even when an argument directly equates `T = String`.
- **Minimal Java repro**:
  ```java
  static <T extends Comparable<T>> T max(java.util.Collection<T> xs) { return null; }
  String s = max(java.util.List.of("a", "b")); // line 194 bails before inspecting args
  ```
- **Minimal fix**: Defer the `j == i && has_var(b, of)` and `!tied` bailouts until after `ja_from_args` / `ja_from_target`: if `bs.eq` or `bs.low` already gives a concrete instantiation (free of `of`), `declared` is only needed when falling back to upper bounds (and `ties` is unnecessary once `bs.eq.len() > 0`). Only check `!b.known()` for `j == i` or bounds that mention `i`.

### B3 — `ja_resolve_whole:555-559` rejects distinct lower bounds
- **Location**: `engine/sem/java_solve.blood:555-559`
- **Rule**: JLS 18.4 — when an inference variable has lower bounds `L_1, ..., L_n` and no equality bounds, its instantiation is `lub(L_1, ..., L_n)`.
- **Cause**: Unlike `ja_resolve:525-533`, `ja_resolve_whole` checks only `q.java_same(t, from[0]) != FITS` and returns `Ty {}` on any two distinct lower bounds (e.g., `Sub` and `Base`, or `Integer` and `Double`).
- **Minimal Java repro**:
  ```java
  static <T> java.util.List<T> pair(T a, T b) { return null; }
  class Base {} class Sub extends Base {}
  var xs = pair(new Sub(), new Base()); // bs.low = [Sub, Base] -> Ty {}
  ```
- **Minimal fix**: When `bs.eq.len() == 0 && bs.low.len() > 1`, mirror `ja_resolve:525-533`: first check if one lower bound is above all others (`java_goes(e, x) == FITS`), then fall back to `java_lub_obj` if it returns a non-intersection `TY_INST` (or `TY_BUILTIN("array")`).

### B4 — `ja_resolve:532` discards array and intersection LUBs
- **Location**: `engine/sem/java_solve.blood:532`
- **Rule**: JLS 4.6, 4.10.3, 4.10.4.
- **Cause**: `if acc.k != TY_INST { return Ty {} }` rejects both `TY_BUILTIN("array")` (from `java_lub_array`, e.g. `lub(String[], Integer[]) = Object[]`) and `TY_BUILTIN("&")` (from `java_lub_least`, which orders any class first via `java_parts_order` at `engine/sem/java.blood:5663-5670`). `Q.java_erased` (`engine/sem/java.blood:1944-1951`) already handles both `"&"` and `"array"`.
- **Minimal Java repro**:
  ```java
  static <T> T pick(T a, T b) { return a; }
  Object[] a = pick(new String[0], new Integer[0]); // lub is Object[] (TY_BUILTIN("array")) -> Ty {}
  java.util.AbstractList<?> b = pick(new java.util.ArrayList<>(), new java.util.LinkedList<>()); // lub is "&" -> Ty {}
  ```
- **Minimal fix**: Replace `if acc.k != TY_INST { return Ty {} }` with `if !acc.known() { return Ty {} }` (or guard `acc.is_b("&")` with `acc.args.len() > 0 && acc.args[0].known()`, noting that for multiple unrelated interfaces with no class, `java_parts_order` picks a deterministic first interface).

### B5 — `ja_resolve:543-550` & `ja_resolve_whole:561-568` lack intersection GLB handling
- **Location**: `engine/sem/java_solve.blood:543-550, 561-568`
- **Rule**: JLS 18.4, 4.9, 4.6.
- **Cause**: When `bs.up ∪ declared` contains incomparable types (e.g., class `Number` and interface `Comparable`), neither is a subtype of the other, so both functions return `Ty {}`. For erasure in `ja_resolve`, when there is exactly one class type among the maximal lower bounds (and all others are interfaces), JLS 4.9 requires the class to appear first in the intersection, so the erasure is unambiguously that class.
- **Minimal fix**: In `ja_resolve`, if no single `t` is below all others, check if `all` contains a single class (non-interface) `c` that is not a subtype of another class in `all` (or return `c` only when all other entries are interfaces).

### B6 — `ja_below:384,390` rejects `TY_VAR` args, nested `TY_INST`, nested arrays, and matching wildcards
- **Location**: `engine/sem/java_solve.blood:384,390`
- **Rule**: JLS 18.2.3, 4.5.1.
- **Cause**:
  1. Line 384 (`t.k != TY_INST`): if `t` is a type variable `L extends List<String>` passed to `List<T>`, `ja_below` never checks `q.java_bounds(t)`.
  2. Line 390 (`x.k != TY_VAR`): rejects nested parameterized parameters like `List<List<T>>` or `List<T[]>` (contrast `ja_match:262-265`, which recurses on nested `TY_INST`).
  3. Line 390 (`y.w != 0`): rejects matching wildcard arguments such as `List<? extends String>` passed to `List<? extends T>` (reduces to `bs.low.push(String)`) and `List<? super String>` passed to `List<? super T>` (reduces to `bs.up.push(String)`).
- **Minimal fix**:
  - When `t.k == TY_VAR`, check `q.java_bounds(t)` for a bound compatible with `p.r`.
  - When `x.w == y.w && (x.w == W_EXTENDS || x.w == W_SUPER)`, strip both wildcards (`java_plain`) and push `y` to `bs.low` / `bs.up` respectively (or recurse if `x` is nested `TY_INST`).
  - Recurse on nested `TY_INST` / `array` as in `ja_match:262-265`.

### B7 — `ja_from_target:415` and `ja_match:256,262` reject arrays and wildcarded positions
- **Location**: `engine/sem/java_solve.blood:415` (`Q.ja_from_target`), `256,262` (`Q.ja_match`)
- **Rule**: JLS 18.2.2, 18.2.3.
- **Cause**:
  1. `ja_from_target:415` checks `if gives.k != TY_INST { return false }`, so `<T> T[] empty()` assigned to `String[]` fails immediately (and `Object` target also fails).
  2. `ja_match:256` rejects `u.w != 0` (e.g., target `List<? extends String>` against return `List<? extends T>`).
  3. `ja_match:262` rejects `u.k != TY_INST || z.k != TY_INST`, failing on `List<T[]>` against `List<String[]>`.
- **Minimal fix**: Handle `gives.is_b("array")` in `ja_from_target` (if `want.is_b("array") && java_rank_of(want.arg(0)) == 99`, recurse on element types; if `want` is `Object`/`Cloneable`/`Serializable`, return `true`) and mirror array/matching-wildcard recursion in `ja_match`.

### B8 — `ja_place:491` rejects unrelated wildcarded class type arguments
- **Location**: `engine/sem/java_solve.blood:491`
- **Rule**: JLS 4.5.2.
- **Cause**: `for x in h.args { if !x.known() || x.w != 0 { return (true, Ty {}) } }` aborts even when `to` does not mention the wildcarded class type parameter (e.g., `Map<String, ? extends Number> m; m.put(foo(), ...)` where `to` mentions only `K`, not `V`).
- **Minimal fix**: Check `for idx in 0..h.args.len() { if java_mentions(to, own, idx) && (!h.args[idx].known() || h.args[idx].w != 0) { return (true, Ty {}) } }`.

### B9 — `ja_place:468,473,480` narrow handling of bare `TY_VAR` and `bs.low`/`bs.up`
- **Location**: `engine/sem/java_solve.blood:468,473,480`
- **Cause**:
  - `ja_only_plain` (`line 500`) requires `t.k == TY_INST`, so lines 468 and 473 do not fire when `to` is a bare `TY_VAR`.
  - When an outer call has both `bs.low` and `bs.up` with empty `bs.eq` (e.g., `List<Number> r = box(emptyList(), ints)` where `box` takes `(List<T>, List<T>)`), line 480 pushes `Ty {}`, leaving `emptyList()` with target `List<Ty {}>`.
- **Minimal fix**: Low-priority enhancement; requires care not to over-constrain invariant contexts like `box(emptyList(), ints)`.

### B10 — `ja_is_poly:368,370` lacks `ja_no_args` fallback and raw-receiver check
- **Location**: `engine/sem/java_solve.blood:368,370`
- **Rule**: JLS 4.8, 15.12.
- **Cause**:
  1. If `ex_find` fails (`!h.ok || h.others.len() > 0`), `ja_is_poly` returns `.None` even when `jattr_ty` already resolved a 0-arg call (such as `getClass()` or `toString()`) via `ja_no_args`, forcing `ja_from_args:349` to set `sure = false`.
  2. For a generic method on a raw receiver, `ja_is_poly` returns `.Some(true)` instead of `.Some(false)` (per JLS 4.8 its return type is erased, not poly).
- **Minimal fix**: Fall back to `q.ja_no_args(cx, mut a, e)` on line 368 when `ex_find` fails (returning `.Some(false)` if `getClass` or non-generic). Check raw receiver before returning `has_var(ret, h.r)`.

### B11 — `ja_gives:68` bails out on unqualified `getClass()`
- **Location**: `engine/sem/java_solve.blood:68`
- **Rule**: JLS 4.3.2 — unqualified `getClass()` inside class `C` has receiver `this` and type `Class<? extends |C|>`.
- **Minimal fix**: When `n.f & JF_RECV == 0`, compute `of = q.java_erased(q.self_ty(cx.file, q.enclosing(cx.file, cx.toks[n.t.to_u64()].at)))` instead of returning `Ty {}`.

### B12 — Record implicit canonical constructors fail `bare` / `is_callable` checks
- **Location**: `engine/sem/java_solve.blood:206` (`Q.ja_solve_whole`), `439` (`Q.ja_place`), `634` (`Q.ja_passed_in`)
- **Cause**: For a record `Pair<A, B>(A first, B second)` without an explicitly written constructor, `h.r` is the `K_RECORD` symbol (`bare == true`, `!is_callable`). `ja_solve_whole:206` requires 0 args (`n.n == 1 + recv + body`), and `ja_place:439` / `ja_passed_in:634` reject `!is_callable`.
- **Minimal fix**: Check `y.flags & S_RECORD != 0` and read component types via `q.jp_parts(h.r)` / `q.java_sig` (matching `engine/sem/java_attr.blood:839`).

### B13 — Deliberate solver simplifications (documented for completeness)
- `ja_solve_whole:184`: returns `Ty {}` for calls with explicit type arguments (`<String>emptyList()`).
- `ja_solve_whole:185`, `ja_diamond_ty:30`: returns `Ty {}` for diamond `new C<>(...)` when the constructor declares its own type parameters.
- `ja_tie:224,238-243`: rejects non-`TY_INST` bounds `b`, does not unwrap `J_PAREN` around `C::new`, rejects non-`C::new` args mentioning `j`, and rejects non-generic `C::new` (`tparams.len == 0`).
- `ja_from_lambda:296,300`: rejects non-bare-`TY_VAR` functional return types (e.g., `Supplier<List<T>>`) and block/nested-lambda/mref/conditional/switch bodies.

### B14 — Narrow gaps in `ja_plain_arg`
- **Location**: `engine/sem/java_solve.blood:585-601`
- **Cause**: Falls into `_ => return Ty {}` for `J_CAST` (already explicitly cast) and skips `JM_ARRAY_CLONE`, `JM_VALUES`, `JM_VALUEOF` at line 597 (all have exact non-erased return types).

---

## 3. Minor Hygiene / Defensive Notes

1. **Unchecked `t.to_u64() - 1` token index**: Lines 239 (`ja_tie`), 370 (`ja_is_poly`), 454 (`ja_place`), and 648 (`ja_passed_in`) index `cx.toks[t.to_u64() - 1]` without checking `t > 0` (contrast line 184, which checks `n.t > 0`). Only reachable on malformed files.
2. **`ja_from_target:410` boolean vs numeric unboxing**: `java_rank_of(q.java_unboxed(t)) < 99` treats `boolean` (rank 0) together with numeric primitives (ranks 1–6). Only observable on ill-typed Java (`boolean b = id((byte) 1)`).
3. **`ja_resolve:532` redundant self-LUB**: Starts `for t in bs.low` at index 0, computing `java_lub_obj(bs.low[0], bs.low[0])` on the first iteration. Starting at `1..bs.low.len()` avoids the extra call.
4. **`ja_place:436` dead duplicate call**: Calls `q.ja_enter(cx)` right before line 437 unconditionally calls `q.ja_enter(cx)`.
5. **`ja_solve_whole:207` unchecked conversion nuance**: When `bs.eq.len() > 0` and a separate argument is a raw type (`sure = false`), skipping erasure does not strictly match JLS 18.5.2.6 (invocation-level erasure on unchecked conversion).
6. **`ja_from_target:406-413` primitive widening nuance**: For `long l = f()` with no lower bounds, line 411 pushes `Long` to `bs.eq`. When a lower bound that unboxes (e.g., `Integer` or `Short`) is already present, line 410 preserves it without adding `Long`.

---

## 4. False Alarms Checked & Cleared

- **`a.solved` / `a.solving` key collision between `ja_gives_ty` and `ja_passed_ty`**: Cleared — `ja_gives_ty` is only called on `J_CALL` (`engine/sem/java_attr.blood:191`) and `ja_passed_ty` is only called from `ja_sam` on `J_LAMBDA`/`J_MREF` (`engine/sem/java_attr.blood:1248,1259`), which are disjoint node kinds.
- **Unwrapped `J_PAREN` on `skip` in `ja_from_args:328,330`**: Cleared — both callers (`ja_place:427` and `ja_passed_in:625`) already strip enclosing `J_PAREN` before passing `skip`.
- **`java_goes(to, from)` argument order in `ja_resolve:528,547` and `ja_resolve_whole:565`**: Cleared — `java_goes(to, from) == FITS` means `from <: to` (`engine/sem/java_ex.blood:424-425`). LUB (`line 528`) checks `java_goes(e, x)` (`x <: e`); GLB (`lines 547, 565`) checks `java_goes(s, t)` (`t <: s`). Both match.
- **Wildcard bound direction in `ja_match:259` and `ja_below:391`**: Cleared — verified against JLS 4.5.1 and 18.2.3 (`? extends` gives `bs.up` in `ja_match` and `bs.low` in `ja_below`; `? super` gives `bs.low` in `ja_match` and `bs.up` in `ja_below`).
- **`ja_from_target:416` rejecting `want.k == TY_VAR`**: Cleared — for `gives = List<T>` and a non-inference type variable `want = X extends List<String>`, `List<T>` is not assignable to `X` under JLS 18.2.2.
- **`ja_no_args:115` calling `q.self_ty(cx.file, at)`**: Cleared — `engine/sem/scope.blood:498` delegates directly to `q.java_self`, preserving the class's type parameters.
- **`ja_place:428,439,441,447` returning `(true, Ty {})`**: Cleared — correctly distinguishes "in a target context whose type is unknown" (causing `ja_from_target` to return `false`) from "no target context" (`(false, Ty {})`).
- **`ja_is_poly:372` returning `.None` for bare `ret = T` or `T[]`**: Cleared — prevents `ja_from_args:353` from assuming an outer class is known when even the outermost class depends on inference.
- **`ja_plain_arg:590` returning `b` for `JN_LOCAL`**: Cleared — local variables cannot have a mismatched erased descriptor at the bytecode boundary.
- **`ja_param:13` redundant `q.java_erased(t)`**: Cleared — `ja_solve_whole:210` calls `ja_enter` (resetting `q.nesting = 0`), so `over(14)` cannot fire on the second erasure.
- **`ja_diamond_ty:35` rejecting `t.w != 0`**: Cleared — JLS 15.9.2 requires inferred type arguments of anonymous diamond classes to be denotable (no wildcards).
- **`ja_tie:226-228` `java_as(b, t.r)` direction**: Cleared — under JLS 4.10.2 / 8.1.5 a class can implement a generic superinterface with only one parameterization, so `C <: b` and `C <: t` uniquely equates the type arguments of `up` and `t`.
- **`ja_below:381` rejecting `int[]` for `T[]`**: Cleared — primitive arrays are not subtypes of reference arrays (JLS 5.2 / 18.2.2).
- **`ja_from_target:406-411` with `want = void`**: Cleared — `ja_wanted` (`engine/sem/java_attr.blood:476`) only yields a target type from value-returning contexts.
- **`ja_from_args:326` potential `seen.len() - 1` underflow**: Cleared — line 317 already returned `false` if `ps.len() == 0 && to > from`, so `seen.len() > 0` whenever the `for k in from..to` loop executes.

---

## 5. Recommended Fix Order

1. **F1** (`ja_gives_ty:53`, `ja_passed_ty:618`) — tiny guard, stops permanent `a.solved` poisoning.
2. **F2** (`ja_gives:82`, `ja_place:489`, `ja_passed_in:658`) — set `q.at_file`/`q.at_sym` before `q.java_inside(own)`.
3. **F3** (`ja_resolve:539`) — add `t.r == m` check to `throws` loop.
4. **F4 + F5 + F6** (`ja_gives:78,81-82`, `ja_gives_as:174`, `ja_no_args_in:145`, `ja_passed_in:644`) — `S_STATIC` checks, raw-receiver erasure per JLS 4.8, top-level wildcard normalization per JLS 5.1.10.
5. **F7 + F8 + F9** (`ja_place:480-481`, `ja_from_args:316,328`, `ja_place:446`) — `bs.eq` consistency, varargs `ja_needs` unwrap, `ja_spreads` instead of `ja_spread`.
6. **B3 + B4 + B1** (`ja_resolve_whole:555-559`, `ja_resolve:532`, `JA_SOLVING`) — LUB support in `ja_resolve_whole`, array/intersection LUBs in `ja_resolve`, then profile `JA_SOLVING`.
7. **B2 + B6 + B7 + B8** — defer F-bound/`ja_tie` bailouts past `ja_from_args`, extend `ja_below`/`ja_match`/`ja_from_target` for arrays/matching wildcards/`TY_VAR` bounds, scope `ja_place:491` to mentioned args.
