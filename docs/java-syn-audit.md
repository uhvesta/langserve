# Java Syntax Audit: `engine/syn/java.blood` and `engine/syn/java_tree.blood`

Audit base: `6bcdb06d` (static code analysis against JLS Ch. 3, Ch. 7–9, Ch. 14–15; no compiler or runtime executed).
Scope: `engine/syn/java.blood` (1,358 lines) and `engine/syn/java_tree.blood` (1,078 lines), plus direct helper/consumer cross-references in `engine/syn/lex.blood`, `engine/syn/parser.blood`, `engine/syn/file.blood`, `engine/sem/java.blood`, `engine/sem/java_ex.blood`, `engine/sem/java_flow.blood`, and `engine/sem/scope.blood`.

---

## Summary Table

| ID | Severity | Area | File & Line(s) |
|---|---|---|---|
| BUG-01 | High | `sealed` followed by `@Anno` | `engine/syn/java.blood:218`, `engine/syn/java_tree.blood:982-983` |
| BUG-02 | High | `non-sealed` validation & EOF bounds | `engine/syn/java.blood:230-235`, `engine/syn/java_tree.blood:825, 980` |
| BUG-03 | High | Missing `module-info.java` support in `JTree` | `engine/syn/java_tree.blood:172-185` |
| BUG-04 | High | `yield` as label, compound-assign target, package segment, and `yield()` | `engine/syn/java.blood:39, 355`, `engine/syn/java_tree.blood:245, 256, 791, 801` |
| BUG-05 | High | Pattern variable named `when` | `engine/syn/java.blood:338`, `engine/syn/java_tree.blood:659` |
| BUG-06 | High | `java_tparams` binds annotation names & arg idents as `L_TPARAM` | `engine/syn/java.blood:559-573` |
| BUG-07 | High | `java_targs` / `java_exprs` fail on `@Anno(...)` in `<...>` and `Outer<A>.Inner<B, C>` | `engine/syn/java.blood:250-271, 1278-1287` |
| BUG-08 | High | `JP.for_` fails on `for (T x[] : ...)` | `engine/syn/java_tree.blood:872` |
| BUG-09 | High | `java_decl` rejects `int a @A []` (and `scope.blood` skips only `' '`) | `engine/syn/java.blood:1056, 1064`, `engine/sem/scope.blood:399-404` |
| BUG-10 | Medium | `JP.primary` fails on `Outer.@A Inner.class` and `Outer.@A Inner::new` | `engine/syn/java_tree.blood:588, 622-625` |
| BUG-11 | Medium | `java_stmt` `case` skips binding after `null,` and stops at ternary `:` | `engine/syn/java.blood:1196-1200` |
| BUG-12 | Medium | `permits` matches package name `permits.B` and ignores `;`/`}` on error | `engine/syn/java.blood:785-790` |
| BUG-13 | Medium | `JP.primary` / `JP.lambda` accept invalid bare `var x -> x` | `engine/syn/java_tree.blood:440, 574` |
| BUG-14 | Medium | `JP.param` records qualifier instead of `this` on `Outer.this` | `engine/syn/java_tree.blood:478-481` (impact: `engine/sem/java_flow.blood:990`) |
| BUG-15 | Medium | Unguarded `past_ann` calls can step past `toks.len` on trailing `@` | `engine/syn/java_tree.blood:995, 1044`, `engine/sem/java_ex.blood:103-108` |
| BUG-16 | Medium | `JP.switch` error recovery jumps backwards to `{` | `engine/syn/java_tree.blood:682` |
| BUG-17 | Medium | Java lexer gaps: text block newline/escapes & unicode escapes | `engine/syn/lex.blood:241-286, 641-646, 916, 928, 1126-1131, 1384, 1395` |
| BUG-18 | Low | Minor parser defects (`parent = NONE`, silent `open`/`module`, dead `>>`/`>>>`, 4000-byte `params` cap, `switch` LP guard, unrestricted `<>`, raw `@UtilityClass` scan) | Multiple (detailed below) |

---

## Real Bugs

### BUG-01 — `sealed` followed by an annotation breaks class/interface parsing (High)

- **Locations:** `engine/syn/java.blood:218` (`java_mods`), `engine/syn/java_tree.blood:982-983` (`JP.member`)
- **JLS rule:** JLS §8.1.1, §9.1.1 — class and interface modifiers (including annotations and `sealed`) may appear in any order.
- **Minimal repro:**
  ```java
  sealed @Deprecated class A permits B {}
  final class B extends A {}
  ```
  (Same for `sealed @Deprecated interface I permits B {}`.)
- **Expected vs. Actual:**
  - *Expected:* `sealed` is accepted as a modifier, `@Deprecated` is skipped as an annotation, and `class A` / `interface I` is parsed normally.
  - *Actual:* Both `java_mods` (`t.h == JV_SEALED && n.kind == T_IDENT`) and `JP.member` (`if t.h == JV_SEALED && !p.next_ident(1) { break }`) reject `@` (`T_PUNCT`). `java.blood` attempts to parse `sealed` as a field/method return type, emits `<identifier> expected`, resynchronizes, and drops `A`. `java_tree.blood` calls `p.fail()`, aborting deep checks for the file.
- **Minimal fix:** Accept `sealed` when followed by either `T_IDENT` or an annotation (`@` followed by `T_IDENT` where hash != `JV_INTERFACE`).

### BUG-02 — `non-sealed` handling skips validation, adjacency, and EOF bounds (High)

- **Locations:** `engine/syn/java.blood:230-235` (`java_mods`), `engine/syn/java_tree.blood:825` (`JP.class_here`), `engine/syn/java_tree.blood:980` (`JP.member`)
- **JLS rule:** JLS §3.9 — `non-sealed` is a hyphenated contextual keyword; the exact sequence `non`, `-`, `sealed` must appear with no intervening whitespace or comments.
- **Minimal repros:**
  ```java
  // 1) Invalid EOF truncation (triggers out-of-bounds read in JP.member):
  class C { non-

  // 2) Invalid modifier forms silently accepted:
  non-final class C {}
  non - sealed class D {}

  // 3) Statement starting with `non` in JP.class_here skips 3 arbitrary tokens:
  void f(int non) { non = 1; }
  ```
- **Expected vs. Actual:**
  - *Expected:* Only adjacent `non`, `-`, `sealed` tokens are recognized as the `non-sealed` modifier; malformed sequences fail safely without out-of-bounds indexing.
  - *Actual:*
    - `java_tree.blood:980` checks only `t.h == JV_NON && p.next_is(1, MINUS)` and executes `p.i += 3` without checking `p.i + 3 < p.toks.len()` — on `class C { non-` at EOF, the next loop iteration indexes `p.toks[p.i]` past the end of `p.toks`.
    - `java_tree.blood:825` executes `i += 3` whenever `t.h == JV_NON` without even checking for `-` or `sealed`.
    - Both `java_mods` and `JP.member` accept `non-final` and spaced `non - sealed` as valid modifiers.
- **Minimal fix:** Add a shared helper `is_java_non_sealed(toks, i)` verifying `i + 2 < toks.len`, `toks[i]` is ident `non`, `toks[i + 1]` is punct `-`, `toks[i + 2]` is ident `sealed`, and `toks[i].end == toks[i + 1].at && toks[i + 1].end == toks[i + 2].at`. Use it at all three sites and ensure `i + 3 < toks.len` (or call `p.step()` three times).

### BUG-03 — `engine/syn/java_tree.blood` does not support `module-info.java` (High)

- **Location:** `engine/syn/java_tree.blood:172-185` (`java_tree_into`)
- **JLS rule:** JLS §7.7 — a modular compilation unit has the form `[Annotations] [open] module Name { ModuleDirective... }` and uses the contextual keywords `module`, `open`, `requires`, `transitive`, `exports`, `opens`, `uses`, `provides`, `with`, and `to`.
- **Minimal repro:**
  ```java
  @Deprecated
  open module com.example {
      requires transitive java.sql;
      exports com.example.api to com.other;
      opens com.example.internal;
      uses com.example.spi.Service;
      provides com.example.spi.Service with com.example.impl.ServiceImpl;
  }
  ```
- **Expected vs. Actual:**
  - *Expected:* Valid modular compilation units parse without errors (matching `engine/syn/java.blood:101-119`, which skips `[annotations] [open] module Name { ... }`).
  - *Actual:* `java_tree_into` only skips `package`, `import`, `;`, and `@Anno package ...`. It sends `module`/`open` into `p.member(NONE)`, which fails on the module header and every directive inside `{ ... }`, recording errors in `tree.bad`.
- **Minimal fix:** Mirror `java.blood:101-119` in `java_tree_into` (skip leading annotations when followed by `[open] module <ident>`, then skip up to `{` and past its matching `}` with `past_group`).

### BUG-04 — `yield` fails as a label, compound-assignment target, and package segment (High)

- **Locations:**
  - `engine/syn/java.blood:39` (`JV_NOT_TYPE`), `engine/syn/java.blood:355` (`java_type`)
  - `engine/syn/java_tree.blood:245, 256` (`jt_plain_d`), `engine/syn/java_tree.blood:791, 801` (`JP.stmt_in`)
- **JLS rule:** JLS §3.8, §3.9, §14.7, §14.21, §15.12, §15.26.2 — `yield` is excluded only from `TypeIdentifier` and unqualified method invocations. It remains valid as a package identifier, statement label, and local/field identifier (including compound assignments).
- **Minimal repros:**
  ```java
  // 1) Label named `yield`:
  void f() { yield: while (true) { break yield; } }

  // 2) Compound assignment to variable named `yield`:
  void g(int yield) { yield += 1; yield -= 1; yield <<= 1; yield >>= 1; yield >>>= 1; }

  // 3) Package named `yield`:
  package yield;
  class C { yield.Foo a; com.yield.Foo b; }

  // 4) Invalid unqualified call named `yield`:
  void h() { yield(); }
  ```
- **Expected vs. Actual:**
  - *Expected:* (1), (2), and (3) parse cleanly; (4) is rejected (JLS §15.12).
  - *Actual:*
    - (1) `java_tree.blood:791` does not exclude `COLON`, so `yield:` is parsed as `J_YIELD` and fails on `:`. Even if `COLON` were excluded, line 801 checks `!is_jv_not_type(t.h)`, which also rejects `yield:` because `yield` is in `JV_NOT_TYPE`. (`java.blood:1109, 1146` accepts `yield:`.)
    - (2) `java_tree.blood:791` only excludes `EQ` (`=`), not compound assignments (`+=`, `-=`, `*=`, `/=`, `%=`, `&=`, `|=`, `^=`, `<<=`, `>>=`, `>>>=`). All compound assignments are misparsed as `J_YIELD` and fail.
    - (3) `yield` is the only contextual keyword in `JV_NOT_TYPE` (`java.blood:39`). `java_type` (`java.blood:355`) and `jt_plain_d` (`java_tree.blood:245, 256`) reject `yield.Foo` and `com.yield.Foo`.
    - (4) `java_tree.blood:791` excludes `yield()` (empty parens not followed by `->`) and falls through to `p.expr()`, accepting it as a `J_CALL`.
- **Minimal fix:**
  - In `java_tree.blood:791`, also exclude `COLON` and any token sequence where `java_op(p.toks, p.i + 1).0 == 1` (covers all single- and multi-token assignments including `<<=`, `>>=`, `>>>=`).
  - In `java_tree.blood:801`, allow `JK_YIELD` as a label (exempt `t.h == JK_YIELD`, or check `is_jv_keyword`).
  - In `java_type` (`java.blood:355`) and `jt_plain_d` (`java_tree.blood:245, 256`), allow `yield` when it is a package segment (i.e., followed by `.` and another identifier, not the final type identifier).

### BUG-05 — Pattern variable named `when` breaks `instanceof` and unguarded `switch` cases (High)

- **Locations:** `engine/syn/java.blood:338` (`java_pattern`), `engine/syn/java_tree.blood:659` (`JP.pattern`)
- **JLS rule:** JLS §3.9, §14.11.1, §14.30.1 — `when` is a contextual keyword only at the guard position of a `switch` case label; it is a valid pattern variable name in `instanceof` and in unguarded `switch` patterns.
- **Minimal repros:**
  ```java
  void f(Object o) {
      if (o instanceof String when) {
          System.out.println(when);
      }
      switch (o) {
          case String when -> System.out.println(when);
          default -> {}
      }
      switch (o) {
          case String when when !when.isEmpty() -> {}
          default -> {}
      }
  }
  ```
- **Expected vs. Actual:**
  - *Expected:* All three bind `when` as a `String` pattern variable and parse cleanly.
  - *Actual:*
    - `instanceof String when`: `java_tree.blood:659` only allows `when` if immediately followed by another `when`. Seeing `)`, it leaves `when` unconsumed and `p.need(RP)` fails. `java.blood:338` unconditionally rejects `n.h == JV_WHEN`, failing to bind `when`.
    - `case String when ->`: `java_tree.blood:659` returns `false`; `JP.case:703` falls back to `p.binary(2)` (consuming `String`); line 709 then treats `when` as a guard keyword followed by `->` and fails. `java.blood:338` fails to bind `when`.
    - `case String when when !when.isEmpty() ->`: works in `java_tree.blood:659`, but `java.blood:338` still refuses to bind `when`.
- **Minimal fix:** Treat `when` as a pattern binding variable whenever (a) parsing an `instanceof` pattern (no guard is permitted there), or (b) the next token is `:`, `->`, `,`, `)`, or `when`.

### BUG-06 — `java_tparams` binds annotation names and annotation-arg identifiers as `L_TPARAM` (High)

- **Location:** `engine/syn/java.blood:559-573` (`java_tparams`)
- **JLS rule:** JLS §4.4, §8.1.2, §8.4.4, §9.7.4 — type parameter declarations and their bounds may carry type-use annotations (including qualified names and parenthesized element values containing commas).
- **Minimal repros:**
  ```java
  class Box<@NonNull T, @pkg.Anno(a, b) U extends @Tag(x, y) Bound> {
      T value;
  }
  ```
- **Expected vs. Actual:**
  - *Expected:* `T` and `U` are bound as `L_TPARAM` locals.
  - *Actual:* `java_tparams` never skips `@Annotation(...)` or `(...)` groups. At `d == 1`, it binds `NonNull` instead of `T`, binds `pkg` instead of `U`, and treats commas inside `(a, b)` and `(x, y)` as type-parameter separators, binding `b` and `y` as bogus `L_TPARAM` locals.
- **Minimal fix:** Inside the `for` loop (switched to a `while` loop), skip annotations with `java_ann_end(p, i)` when `is_punct(t, AT) && i + 1 < b && p.toks[i + 1].kind == T_IDENT`, and skip `is_open(t)` groups with `past_group(p.toks, i)`.

### BUG-07 — `java_targs` and `java_exprs` fail on `@Anno(...)` in type arguments and `Outer<A>.Inner<B, C>` (High)

- **Locations:** `engine/syn/java.blood:250-271` (`java_targs`), `engine/syn/java.blood:1278-1287` (`java_exprs`)
- **JLS rule:** JLS §4.5.1, §9.7.4 — type arguments may contain type-use annotations with argument lists, and qualified generic types may nest arbitrarily (`Outer<A>.Inner<B, C>`).
- **Minimal repros:**
  ```java
  // 1) Annotation arguments inside `<...>`:
  Map<@Size(min = 1) String, Integer> m = new HashMap<@Size(min = 1) String, Integer>();
  void g() { f(x -> new HashMap<@Size(min = 1) String, Integer>(), y); }

  // 2) Qualified generic type with nested type arguments after `instanceof`:
  void f(Object o) {
      if (o instanceof Outer<A>.Inner<B, C> x) {}
      foo(o instanceof Outer<A>.Inner<B, C> && flag);
  }
  ```
- **Expected vs. Actual:**
  - *Expected:* `java_targs` and `java_exprs` skip the full `<...>` type argument list so `java_expr_end`, `java_commas`, `java_count`, and lambda-body scanning do not split on inner `,`.
  - *Actual:*
    - (1) Both `java_targs:267` and `java_exprs:1284` allow `AT`, but reject `(`, `)`, `=`, string literals, and numeric literals. They abort as soon as `(` follows `@Size`, causing `java_expr_end` and `java_commas` to split at the `,` inside `<...>`.
    - (2) In `java_targs:263`, when scanning `<B, C>`, the backward loop stops at the `>` of `<A>`. Because `toks[j - 1]` is `>` (not `T_IDENT`) and the following token `x` or `&&` is not in `( . :: [ ) {`, `java_targs` returns `i`. `java_commas` then splits `foo(...)` into two arguments instead of one.
- **Minimal fix:** Skip annotations using `java_ann_end` (or `past_ann`) inside both `java_targs` and `java_exprs`. In `java_targs:263`, walk backwards over balanced `<...>` segments when checking for a preceding `instanceof`.
- *Note (heuristic ambiguity):* `foo(a < b, c > (d))` is valid Java (two boolean arguments), and `java_targs:265` treats it as a single generic call because `(` follows `>`. This cannot be disambiguated without type information.

### BUG-08 — `JP.for_` fails on enhanced-for loops with C-style array dimensions (High)

- **Location:** `engine/syn/java_tree.blood:872` (`JP.for_`)
- **JLS rule:** JLS §14.14.2, §10.2 — `EnhancedForStatement` accepts a `VariableDeclaratorId`, which permits trailing `[]` dimensions (with optional type-use annotations) after the variable name.
- **Minimal repro:**
  ```java
  void f(int[][] grid) {
      for (int row[] : grid) {}
      for (int row @A [] : grid) {}
  }
  ```
- **Expected vs. Actual:**
  - *Expected:* Parsed as `J_FOREACH` (matching `engine/syn/java.blood:1056, 1064`, which handles `for (int row[] : grid)`).
  - *Actual:* Line 872 checks `is_punct(p.toks[e + 1], COLON)` directly after `row`. Seeing `[` or `@`, it takes the classic `for (init; cond; update)` branch, parses `int row[]` as `J_LOCAL`, and fails expecting `;` at `:`.
- **Minimal fix:** Scan forward from `e + 1` past any `{@Anno} []` pairs (reusing a non-mutating helper matching `JP.dims`) before checking `is_punct(p.toks[k], COLON)`.

### BUG-09 — `java_decl` rejects local variables with type-use annotations on trailing array dims (High)

- **Locations:** `engine/syn/java.blood:1056, 1064` (`java_decl`), downstream `engine/sem/scope.blood:399-404` (`local_ty_at`)
- **JLS rule:** JLS §14.4, §10.2, §9.7.4 — local variable declarations allow type-use annotations before trailing `[]` dimensions.
- **Minimal repro:**
  ```java
  void f() {
      int a @A [] = new int[1];
      int b @A [];
      int c[] @A [] = new int[1][1];
      int d\t[] = new int[1];
  }
  ```
- **Expected vs. Actual:**
  - *Expected:* `a`, `b`, `c`, and `d` are bound as locals with array types `int[]`, `int[]`, `int[][]`, and `int[]`.
  - *Actual:*
    - `java_decl:1056` only accepts `=`, `;`, `:`, `,`, `)`, or `[]` immediately after the identifier, so `a` and `b` return `false` and are never bound as locals.
    - `java_decl:1064` (`while p.at_p(LB) { p.skip_group() }`) does not skip `@A`, so `c` fails to consume its second dimension `@A []`.
    - Downstream `engine/sem/scope.blood:399-404` scans past `l.nend` skipping only ASCII `' '` — tabs (`\t`), newlines (`\n`), comments (`/* */`), and `@Anno` cause it to stop early and drop trailing `[]` from the resolved type.
- **Minimal fix:** Skip annotations before checking for `[]` at `java_decl:1056`, and call `java_dims(mut p)` at `java_decl:1064`. In `scope.blood:399-404`, skip whitespace/comments/annotations (or store trailing dim count on `Local`).

### BUG-10 — `JP.primary` fails on `Outer.@A Inner.class` and `Outer.@A Inner::new` (Medium)

- **Location:** `engine/syn/java_tree.blood:588, 622-625` (`JP.primary`)
- **JLS rule:** JLS §15.8.2, §15.13, §9.7.4 — type-use annotations are permitted on qualified type segments in class literals and method references.
- **Minimal repro:**
  ```java
  Class<?> c = Outer.@A Inner.class;
  Supplier<?> s = Outer.@A Inner::new;
  ```
  (Compare with `@A Outer.@B Inner.class`, which already works because `JP.primary:563` enters the `AT` branch.)
- **Expected vs. Actual:**
  - *Expected:* Parsed as `J_CLASSLIT` / `J_MREF` over `J_TYPE(Outer.@A Inner)`.
  - *Actual:* Line 588 computes `typed = false` (because `p.toks[p.i + 1]` is `.` and `p.toks[e - 1]` is `Inner`, not `>` or `]`). It emits `J_NAME(Outer)` and enters the postfix loop, where line 624 sees `@` instead of `T_IDENT` and calls `p.fail()`.
- **Minimal fix:** In `JP.primary:588`, also set `typed = true` when `e > p.i + 1` and `e` is followed by `::` or `.class` and any token in `(p.i, e)` is `@` (since an expression field access can never contain `.@Anno`).

### BUG-11 — `java_stmt` `case` handling misses bindings after `null,` and stops at ternary `:` (Medium)

- **Location:** `engine/syn/java.blood:1196-1200` (`java_stmt`)
- **JLS rule:** JLS §14.11.1 — `case null, TypePattern ->` is valid and binds the pattern variable; `when` guard expressions may contain conditional expressions (`a ? b : c`).
- **Minimal repros:**
  ```java
  void f(Object o, boolean flag) {
      switch (o) {
          case null, String s -> System.out.println(s);
          default -> {}
      }
      switch (o) {
          case String s when flag ? true : false -> {}
          default -> {}
      }
  }
  ```
- **Expected vs. Actual:**
  - *Expected:* `s` is bound in the first `case`; the second `case` scans the entire guard expression to `->`.
  - *Actual:*
    - In `case null, String s ->`, `java_pattern` fails on `null`, breaking out of the loop at line 1197. The fallback `while` skips past `String s`, and `java_exprs` never binds `s`.
    - In `case String s when flag ? true : false ->`, line 1200 stops at the ternary `:`, consumes it, and leaves `false -> {}` to be misparsed as a separate statement/lambda.
- **Minimal fix:** In the `case` loop, allow `null,` (skip `null` and `,`) so `java_pattern` still runs on the following pattern. In line 1200, track ternary `?` / `:` nesting (matching `java_else`) so only a top-level `:` terminates the `case` label.

### BUG-12 — `java_type_decl` treats package `permits` as a `permits` clause and ignores `;`/`}` on malformed headers (Medium)

- **Location:** `engine/syn/java.blood:785-790` (`java_type_decl`)
- **JLS rule:** JLS §3.8, §3.9, §7.4, §8.1.6 — `permits` is a valid `PackageIdentifier`.
- **Minimal repros:**
  ```java
  // 1) Package literally named `permits`:
  class A extends permits.B {}

  // 2) Malformed sealed declaration missing `{`:
  sealed class A permits B;
  class C {}
  ```
- **Expected vs. Actual:**
  - *Expected:* (1) `bases` is `permits.B` and `params` is empty. (2) Scanning stops at `;` and `class C` is still parsed.
  - *Actual:* (1) Line 785 matches `p.at_kw(JV_PERMITS)` unconditionally even though `.` follows, breaking out with empty `bases` and setting `sym.params = ".B"`. (2) Line 788 (`while !p.eof() && !p.at_p(LC)`) consumes everything up to the next `{` (swallowing `class C`'s header).
- **Minimal fix:** Guard line 785 with `&& !is_punct(p.peek(1), DOT)`, and stop line 788 on `p.at_p(SEMI) || p.at_p(RC)` in addition to `p.at_p(LC)`.

### BUG-13 — `java_tree.blood` accepts invalid unparenthesized `var x -> x` lambdas (Medium)

- **Locations:** `engine/syn/java_tree.blood:440` (`JP.lambda`), `engine/syn/java_tree.blood:574` (`JP.primary`)
- **JLS rule:** JLS §15.27.1 — `var` in a lambda parameter is permitted only inside parentheses (`(var x) -> x`), never without parentheses.
- **Minimal repro:**
  ```java
  Function<Integer, Integer> f = var x -> x;
  ```
- **Expected vs. Actual:**
  - *Expected:* Rejected as a syntax error (only `(var x) -> x` is valid).
  - *Actual:* Both `JP.primary:574` and `JP.lambda:440` explicitly match `t.h == JV_VAR && p.next_ident(1) && p.next_is(2, ARROW)` and emit a `J_LAMBDA` node with no error.
- **Minimal fix:** Remove the unparenthesized `var x ->` branches from `JP.primary:574` and `JP.lambda:440` (parenthesized `(var x) -> x` is already handled through `JP.param`).

### BUG-14 — `JP.param` stores qualifier token instead of `this` for `Outer.this` (Medium)

- **Locations:** `engine/syn/java_tree.blood:478-481` (`JP.param`); downstream consumer `engine/sem/java_flow.blood:990`
- **JLS rule:** JLS §8.4.1 — receiver parameters of inner class constructors and methods use a qualified `this` (`Outer.this`).
- **Minimal repro:**
  ```java
  class Outer {
      class Inner {
          Inner(Outer Outer.this) {}
      }
  }
  ```
- **Expected vs. Actual:**
  - *Expected:* `J_PARAM.t` points to the `this` token.
  - *Actual:* Line 478 records `let t = p.i.to_u32()` (`Outer`) before line 480 advances past `Outer.` (`while p.next_is(1, DOT) { p.i += 2 }`). Downstream `java_flow.blood:990` checks `cx.toks[p.t].h != KW_THIS`, sees `Outer`, and registers `Outer` as a local parameter variable.
- **Minimal fix:** Move `let t = p.i.to_u32()` after line 480 (and verify `p.toks[p.i].kind == T_IDENT`).

### BUG-15 — Unguarded `past_ann` calls in `JP.member` / `JP.method_end` can index past `toks.len` (Medium)

- **Locations:** `engine/syn/java_tree.blood:995, 1044` (`JP.member`, `JP.method_end`); helper `engine/sem/java_ex.blood:103-108` (`past_ann`)
- **Minimal repro:**
  ```java
  class C { @
  ```
  or `class C { void m() @` at EOF.
- **Expected vs. Actual:**
  - *Expected:* Safe termination at `T_EOF` with a parse error.
  - *Actual:* `past_ann` computes `k = i + 2` and returns `toks.len` (unlike `java_ann_end` at `engine/syn/java.blood:854`, which clamps to `toks.len() - 1`). Neither line 995 nor line 1044 guards `past_ann` with `p.next_ident(1)`, so `p.eof()` then reads `p.toks[p.i]` out of bounds.
- **Minimal fix:** Clamp `past_ann` to `toks.len - 1` when `k >= toks.len`, and guard the calls at lines 995 and 1044 with `p.next_ident(1)`.

### BUG-16 — `JP.switch` error recovery jumps backwards to `{` (Medium)

- **Location:** `engine/syn/java_tree.blood:682` (`JP.switch`)
- **Minimal repro:**
  ```java
  void f(int x) {
      switch (x) { garbage }
      int y = 1;
  }
  ```
- **Expected vs. Actual:**
  - *Expected:* Error recovery skips past the `switch` block's closing `}` so `int y = 1;` is still parsed cleanly.
  - *Actual:* `a` is the `switch` keyword token, so `a + 1` is `(`. `past_group(p.toks, a + 1)` returns the index of `{`, not the index past `}`. After `break`, `p.need(RC)` fails on `{` and leaves `p.i` pointing at `{`, desynchronizing the rest of the method.
- **Minimal fix:** Save the index of `{` before `p.need(LC)` and pass that index to `past_group` when `p.i == was`.

### BUG-17 — Java lexer gaps for text blocks and unicode escapes (Medium)

- **Locations:** `engine/syn/lex.blood:241-252` (`java_escape_one`), `254` (`java_name_cp`), `257-273` (`java_quoted`), `275-286` (`triple`), `641-646, 916, 928, 1126-1131, 1384, 1395`
- **JLS rule:** JLS §3.3 (unicode escape translation prior to lexical tokenization), §3.10.4 (char literals), §3.10.6 (text blocks).
- **Minimal repros:**
  ```java
  // 1) Text block missing required line terminator after opening `"""`:
  String s = """hello""";

  // 2) Unicode-escaped backslash escaping closing quote:
  String q = "\u005c"";
  char c = '\u005c'';

  // 3) Unicode-escaped text block delimiter:
  String tb = \u0022\u0022\u0022
      hi
      \u0022\u0022\u0022;

  // 4) Unicode escape in comment / number / punctuator:
  // \u000a class Escaped {}
  int n = \u0030;
  ```
- **Expected vs. Actual:**
  - (1) `triple` accepts `"""hello"""` without checking for optional horizontal whitespace + line terminator after the opening `"""` (unlike `swift_is_tri` in the same file).
  - (2) `java_quoted` only checks `cp == 0x22`, not `cp == 0x5C` (`\`) or `0x0A`/`0x0D`. On `"\u005c""`, it skips only `\u` (2 bytes) and closes the string prematurely at `"`. Char literals call `quoted` rather than a Java unicode-escape-aware scanner.
  - (3) `lex.blood:641` and `1126` enter `java_quoted` on a leading `\u0022` without checking for triple quotes; `triple` does not decode `\u0022` or `\u005c` inside text blocks.
  - (4) `java_name_cp` includes ASCII digits `0-9`, so `lex.blood:650, 1135` lex `\u0030` as `T_IDENT` rather than `T_NUM`. Escaped newlines inside `//` comments and escaped punctuators (e.g., `\u003B`) are not decoded.
  - *(Note: `docs/java.md:34` already tracks `\uXXXX` inside names as a known limitation.)*
- **Minimal fix:** Add a Java text-block scanner requiring an opening line terminator and recognizing `\u0022`/`\u005c`; handle `cp == 0x5C` and `0x0A`/`0x0D` in `java_quoted` and Java char literals; exclude digits from identifier-start checks at `lex.blood:650, 1135`.

### BUG-18 — Low-severity parser defects (Low)

1. **`engine/syn/java_tree.blood:265` (`jt_args`):** Accepts empty diamond `<>` in arbitrary type positions (e.g. `List<> x;`), not only in class instance creation expressions (JLS §15.9.1).
2. **`engine/syn/java.blood:1339` (`java_exprs`):** Deep-mode anonymous class creation passes `parent = NONE` to `java_anon(mut p, Txt {}, NONE)`, discarding the enclosing `parent` symbol (unlike shallow `java_scan:938`, which passes `parent`).
3. **`engine/syn/java.blood:115-119` (`java_file`):** Top-level `open` or `module` followed by any identifier (e.g., invalid `open class Foo {}`) silently skips the entire `{ ... }` body with no diagnostic.
4. **`engine/syn/java.blood:598` (`java_callable`):** The guard `if e > s + 1 && e - s < 4000` silently leaves `sym.params` empty when a method's parameter list plus `throws` clause reaches 4,000 bytes, dropping both parameter signatures and `throws` types.
5. **`engine/syn/java.blood:1208-1211` (`java_stmt`):** Local type declarations pass `parent = NONE` and `start = k.at`, losing preceding modifiers/annotations from `Sym.start`.
6. **`engine/syn/java.blood:1282-1283` (`java_exprs`):** Dead branches check `pk(">>")` and `pk(">>>")`, which `lex.blood` never emits.
7. **`engine/syn/java_tree.blood:792` (`JP.stmt_in`):** Calls `p.switch()` without verifying `p.next_is(1, LP)` (unlike `JP.primary:576`), so malformed `switch {}` blindly skips two tokens.
8. **`engine/syn/java.blood:819-828` (`java_type_decl`):** Lombok `@UtilityClass` detection runs `contains` on raw source slice `p.src[start..name.at]`, so a comment `/* @UtilityClass */` between modifiers and the class name would trigger it.
9. **`engine/syn/java.blood:204-207` (`java_mods`):** `while p.at_p(DOT) { p.bump(); p.bump() }` does not check `p.peek(1).kind == T_IDENT`, so malformed `@A. class C {}` consumes `class`.

---

## False Alarms Checked

1. **`sym.params` extending past `)`** (`engine/syn/java.blood:595-599`):
   **Intentional by design.** `engine/syn/file.blood:110` explicitly documents:
   `/// Java: a method's or constructor's parameters and what follows: int a, T b) throws X.`
   Downstream `java_throws` (`engine/sem/java.blood:2195-2219`) expects the trailing `throws ...` clause in `y.params`, and `java_params_of` (`engine/sem/java.blood:2137`) stops at `RP`. Similarly, sealed types store their `permits` clause in `sym.params` (`engine/syn/java.blood:789`), documented at `engine/sem/java_decl.blood:85` and consumed by `jd_permits` / `jp_permits`. Only the 4,000-byte cap (BUG-18.4) and `permits` edge cases (BUG-12) are actual defects.

2. **`>>` and `>>>` splitting for nested generics** (`engine/syn/lex.blood:598-614`, `engine/sem/java_ex.blood:21-28`):
   **Works as intended.** `lex` never joins `>` tokens, so `List<List<String>>` and `Map<String, List<Map<K, V>>>` lex as individual `>` tokens. `java_op` reassembles `>>`, `>>>`, `<<`, `>>=`, `>>>=`, and `<<=` only when adjacent (`n.at == t.end`). (Minor note: `java_op:25` lacks an `h == GT` guard for the invalid sequence `<< >=`.)

3. **`n-->0` tokenization** (`engine/syn/lex.blood:937, 1404`):
   **Works as intended.** Special-cases `-` followed by `>` when preceded by `-` to emit `-`, `-`, `>` per JLS §3.2 maximal munch.

4. **Compact record constructor `pmin`/`pmax`** (`engine/syn/java.blood:438-446`):
   Left at `(0, 255)` rather than the record component count, but downstream `java_is_compact_ctor` (`engine/sem/java.blood:2098-2104`) detects compact constructors via `head == at + name.len` and `java_params_of` (`engine/sem/java.blood:2109-2120`) reconstructs their parameters from `jp_parts`.

5. **Trailing `[]` on local/parameter `Local` records in `java.blood`** (`engine/syn/java.blood:740, 1064-1065`):
   `Local` only records `(ty_a, ty_b)` without trailing `[]`, **but** downstream `local_ty_at` (`engine/sem/scope.blood:399-404`) scans past `l.nend` for `[`/`]`/`' '` and wraps the type in `array`. Only non-space separators (`\t`, `\n`, comments, `@Anno`) and `java_decl:1056` rejecting `int a @A []` are real bugs (see BUG-09).

6. **Other contextual keywords as normal identifiers**:
   `module`, `open`, `requires`, `exports`, `opens`, `uses`, `provides`, `with`, `to`, and `transitive` are absent from `JV_MODS`, `JV_NOT_TYPE`, and `JV_KEYWORDS` and work as ordinary identifiers everywhere. `record` is gated on `(` / `<` lookahead and is not in `JV_NOT_TYPE`. `var` works as a variable/field/method name and in `java_decl`, `JP.local`, `java_pattern`, and `(var x) ->`. `default:` / `default ->` are exempted in `java_mods:218` and `JP.member:983`.

7. **`@interface` vs. `@Anno interface`**:
   Disambiguated via `h != JV_INTERFACE` in `java_mods:201`, `JP.member:978`, `JP.class_here:821`, and `jt_plain_d:244`. `java_type_decl:761` checks `is_punct(p.toks[p.i - 3], AT)`, which holds for `@interface Foo` and not for `@Anno interface Foo`.

8. **Modifier/type annotations in standard positions**:
   `@Anno` on regular methods/fields/parameters, `public <T> @A T id(T x)`, `extends @A("x") Base`, `Map.@A Entry`, `Object @A []`, `List<@A String>`, `int @A ... args`, `new Outer.@A Inner()`, `(@A int) -1`, `@A Foo.class`, `@A Foo::bar`, and `catch (final @A E1 | @B E2 e)` all parse properly. Only the specific cases in BUG-01, BUG-06, BUG-07, BUG-09, and BUG-10 fail.

9. **Switch expressions, labels, and patterns**:
   `case null ->`, `case null, default ->`, `default ->`, `case Color.RED ->`, `case (a) ->` (`p.label` guards against lambda/cast confusion), `case String s when f(y -> y > 0) ->` (`JP.args` resets `p.label`), `case Box<String>(String s) ->`, unnamed component `_`, `case 1 -> { yield 1; }`, and shared flag values (`JF_GUARD`/`JF_STATIC`, `JF_DEFAULT`/`JF_CTOR`, `JF_ARROW`/`JF_COMPACT`) across disjoint node kinds (`J_CASE` vs. `J_METHOD`/`J_INIT`) all check out.

10. **Surrogate pair decoding & UTF-8 hashing in `lex.blood`** (`engine/syn/lex.blood:233-239, 696-700`):
    Verified across 2-, 3-, and 4-byte UTF-8 boundaries (`U+00E9`, `U+0800`, `U+10000`); the UTF-8 bit encoding into the FNV hash is exact.

11. **`try`-with-resources edge cases**:
    Trailing semicolons (`try (var r = open();) {}`) and effectively-final resource references (`try (r1; r2) {}`) both parse cleanly in `java_stmt` and `JP.try_`.

12. **Unclosed block comment detection after the last token** (`engine/syn/java.blood:136-161`):
    Starts after `toks[last_k - 1].end` (ignoring `/*` inside strings), skips `//` to `\n`, and treats `/* */` as non-nesting per JLS §3.7.
