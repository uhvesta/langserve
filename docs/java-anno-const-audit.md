# Audit: `engine/sem/java_anno.blood` and `engine/sem/java_const.blood`

Base commit: `6bcdb06d` (static codebase audit against JLS §3.3, §3.10, §4.11, §5.1–§5.6, §9.6–§9.7, §15.8.2, §15.17–§15.29, and JVMS §4.7.16).

## Summary

- **12 verified real bugs / gaps** (8 in `engine/sem/java_anno.blood`, 4 in `engine/sem/java_const.blood`, including 1 portability caveat).
- No edits made to existing source files.

---

## Verified Bugs — `engine/sem/java_anno.blood`

### A1. Annotation without `@Target` accepted on `AT_TYPE_PARAMETER` (wrong-accept / wrong `decl`)
- **Location**: `engine/sem/java_anno.blood:112` (`JAnnoKind.on`)
- **Rule**: JLS §9.6.4.1 — Without `@Target`, an annotation interface is applicable to every declaration context **except** type parameter declarations (and is not applicable to type contexts).
- **Repro**:
  ```java
  @interface A {}
  class C<@A T> {}
  ```
- **Expected**: `decl = false` (compile-time error: annotation not applicable to type parameter declarations).
- **Actual**: `if k.any { return true }` returns `true` for `on == AT_TYPE_PARAMETER` (and for `AT_TYPE_USE` if ever passed).
- **Minimal fix**:
  ```blood
  if k.any { return on & (AT_TYPE_PARAMETER | AT_TYPE_USE) == 0 }
  ```

### A2. `@Target(TYPE_USE)` accepted on `AT_ENUM_CONSTANT` (wrong-accept / wrong `decl`)
- **Location**: `engine/sem/java_anno.blood:114` (`JAnnoKind.on`)
- **Rule**: JLS §9.6.4.1 — `TYPE_USE` applies to type contexts (§4.11) plus type declarations (including annotation interface declarations) and type parameter declarations. Enum constant declarations are field declarations with no written type.
- **Repro**:
  ```java
  import java.lang.annotation.*;
  @Target(ElementType.TYPE_USE) @interface A {}
  enum E { @A X }
  ```
- **Expected**: `decl = false`, `type_use = false` (compile-time error: not applicable to this kind of declaration).
- **Actual**: `on & (AT_TYPE | AT_ANNOTATION_TYPE | AT_TYPE_PARAMETER | AT_ENUM_CONSTANT) != 0` matches `AT_ENUM_CONSTANT` and returns `true`.
- **Minimal fix**: Remove `AT_ENUM_CONSTANT` from line 114:
  ```blood
  if t & AT_TYPE_USE != 0 && on & (AT_TYPE | AT_ANNOTATION_TYPE | AT_TYPE_PARAMETER) != 0 { return true }
  ```

### A3. `SOURCE`-retained repeatable annotation drops `args` when container is `CLASS`/`RUNTIME`-retained (wrong-bytecode)
- **Location**: `engine/sem/java_anno.blood:72` (`Q.jattr_annos`) and `engine/sem/java_anno.blood:104` (`Q.jattr_keeps_anno`)
- **Rule**: JLS §9.6.3, §9.6.4.2, §9.7.5 — A repeatable annotation with `@Retention(SOURCE)` may legally have a container with `@Retention(CLASS)` (the default) or `@Retention(RUNTIME)`. Repeated uses synthesize the container annotation, which class files retain.
- **Repro**:
  ```java
  import java.lang.annotation.*;
  @Retention(RetentionPolicy.SOURCE) @Repeatable(As.class) @interface A { int value(); }
  @interface As { A[] value(); } // default CLASS retention
  class T { @A(1) @A(2) int f; }
  ```
- **Expected**: `x.args` is populated (`value=Int(1)`, `value=Int(2)`) so the back end can emit `@As({@A(1), @A(2)})`; `jattr_keeps_anno` returns `Some(true)`.
- **Actual**: `if k.keep != JK_SOURCE` leaves `x.args` empty `[]`, and `jattr_keeps_anno` returns `Some(false)`.
- **Minimal fix**: Populate `x.args` when `k.keep != JK_SOURCE || (x.box_.file != NONE && x.box_keep != JK_SOURCE)`. In `jattr_keeps_anno`, track repeated annotation `Ref`s and return `Some(true)` if any repeats with `box_keep != JK_SOURCE`.

### A4. `ja_takes_type_anno` sets `type_use = true` on package-qualified types and static nested types (wrong `type_use` / wrong-bytecode)
- **Location**: `engine/sem/java_anno.blood:121-130` (`ja_takes_type_anno`)
- **Rule**: JLS §9.7.4 — A `TYPE_USE` annotation may not precede a package name (`@A java.lang.String`) or a static enclosing class name (`@A Outer.StaticNested`). It is legal only before a simple type name or a non-static enclosing class name (`@A Outer.Inner`, annotating `Outer`).
- **Repro**:
  ```java
  import java.lang.annotation.*;
  @Target({ElementType.TYPE_USE, ElementType.FIELD}) @interface A {}
  class Outer { static class S {} }
  class T { @A java.lang.String s; @A Outer.S os; }
  ```
- **Expected**: `type_use = false` (declaration annotation only; compile-time error if `@Target(TYPE_USE)` alone).
- **Actual**: Lines 127–129 only reject `void` and `var` and return `Some(true)` for any qualified name.
- **Minimal fix**: When `cx.toks[i]` is followed by `.`, resolve the qualifier prefix; return `Some(false)` if it resolves to a package or if the qualified member is a `static` nested type, and `Some(true)` only for non-static enclosing types (or simple type names).

### A5. Illegal narrowing and out-of-range primitive conversions in element values (wrong-accept / wrong-bytecode)
- **Location**: `engine/sem/java_anno.blood:275-281` (`Q.ja_anno_value`)
- **Rule**: JLS §9.7.1 & §5.2 — Element values must be assignment-compatible with the element type: widening primitive conversion, or narrowing from a constant `int`/`short`/`char`/`byte` to `byte`/`short`/`char` only when representable in the target range. Narrowing from `long`, `float`, or `double` to a narrower integral type, `double` to `float`, `byte` to `char`, or out-of-range narrowing is a compile-time error.
- **Repro**:
  ```java
  @interface A { byte b(); char c(); int i(); long l(); }
  @A(b = 200, c = -1, i = 1.5, l = 1.5f)
  class T {}
  ```
- **Expected**: `.None` (compile-time error: incompatible types / possible lossy conversion).
- **Actual**: `q.ja_const_as(v, t)` calls `jk_as`, silently truncating/clamping to `Const('B', Byte(-56))`, `Const('C', Char(65535))`, `Const('I', Int(1))`, `Const('J', Long(1))`.
- **Minimal fix**: Replace `q.ja_const_as(v, t)` with an assignment-context helper matching JLS §5.2: allow identity, widening primitive conversion (excluding `byte` -> `char`), `String` -> `String`, and narrowing from `Int`/`Short`/`Char`/`Byte` to `byte`/`short`/`char` only when `jk_holds(v, t.name)` is true; otherwise return `.None`.

### A6. Enum element value accepts `null`, wrong enum, non-constants, and trailing tokens (wrong-accept / wrong-bytecode)
- **Location**: `engine/sem/java_anno.blood:290-292` (`Q.ja_anno_value`)
- **Rule**: JLS §9.7.1 — An element of enum type `T` must be a simple or qualified name denoting an enum constant declared by `T` (never `null`, never a constant of another enum, never a variable or compound expression).
- **Repro**:
  ```java
  enum E { A }
  enum F { B }
  @interface Ann { E e(); }
  @Ann(e = null) class T1 {}
  @Ann(e = F.B) class T2 {}
  @Ann(e = E.NO_SUCH) class T3 {}
  @Ann(e = 1 + x) class T4 {}
  ```
- **Expected**: `.None` for all four (`null` is lexed as `T_IDENT` with `h == KW_NULL`, see `engine/sem/expr.blood:17`).
- **Actual**: Returns `.Enum("LE;", "null")`, `.Enum("LE;", "B")`, `.Enum("LE;", "NO_SUCH")`, `.Enum("LE;", "x")` because only `cx.toks[z - 1].kind == T_IDENT` is checked.
- **Minimal fix**: Reject `KW_NULL`; require `[x, z)` to be a pure simple or dotted identifier sequence; resolve it and verify the symbol has `kind == K_CONST` and `parent == t.r.sym` (same `file`).

### A7. `Class<?>` element value accepts illegal class literals and ignores type argument bounds (wrong-accept / wrong-bytecode)
- **Location**: `engine/sem/java_anno.blood:283-289` (`Q.ja_anno_value`)
- **Rule**: JLS §15.8.2 & §9.7.1 — A class literal cannot be parameterized (`List<String>.class`), a type variable (`T.class`), an array of `void` (`void[].class`), annotated (`@B String.class`), or an intersection/union type; and its type must be assignable to the element's `Class<...>` type argument.
- **Repro**:
  ```java
  import java.util.List;
  @interface A { Class<?> c(); Class<? extends Number> n(); }
  class G<T> {
      @A(c = List<String>.class, n = String.class) int f1;
      @A(c = T.class, n = Integer.class) int f2;
      @A(c = void[].class, n = Integer.class) int f3;
      @A(c = @Deprecated String.class, n = Integer.class) int f4;
  }
  ```
- **Expected**: `.None` for all four.
- **Actual**: `java_type_at` accepts type arguments (`engine/sem/java.blood:5051`), leading `@Anno`/`final` (`engine/sem/java.blood:5086`), `|`/`&` (`engine/sem/java.blood:5057,5071`), and `void[]` (`engine/sem/java.blood:5110`); `jattr_desc` erases `TY_VAR` (`engine/sem/java_attr.blood:1609`). Line 283 never inspects `t.args`.
- **Minimal fix**: Reject `<`, `@`, `|`, `&`, and `final` tokens in `[x, z - 2)`; reject `TY_VAR` and array element type `void`; check `Class<...>` type argument compatibility when `t.args.len() == 1`.

### A8. Trailing tokens silently ignored after `{ ... }` arrays and nested `@Anno`; missing element-list checks (wrong-accept)
- **Location**: `engine/sem/java_anno.blood:261-274` (`Q.ja_anno_value`), `engine/sem/java_anno.blood:222-245` (`Q.ja_anno_args`)
- **Rule**: JLS §9.7.1, §9.7.3 & JVMS §4.7.16 — An element value must span all of `[x, z)`; an annotation may not repeat the same element name (JVMS §4.7.16 forbids duplicate `element_name_index`); shorthand `value` may only be used when it is the sole element.
- **Repro**:
  ```java
  @A(arr = {1} bogus, sub = @B extra)
  @C(x = 1, x = 2)
  @D(1, x = 2)
  ```
- **Expected**: `.None` for all three.
- **Actual**:
  - Array branch sets `end = z - 1` without checking `is_punct(cx.toks[z - 1], RC) && past_group(cx.toks, x) == z`.
  - Nested annotation branch does not check `past_ann(cx.toks, x) == z`.
  - `ja_anno_args` pushes duplicate `(h, name, v)` entries and allows omitted `value =` when `at.len() - 1 > 1`.
- **Minimal fix**:
  - Check `is_punct(cx.toks[z - 1], RC) && past_group(cx.toks, x) == z` (line 261) and `past_ann(cx.toks, x) == z` (line 269).
  - Track seen element hashes in `ja_anno_args` (return `.None` on duplicate) and reject omitted `name =` when `at.len() - 1 > 1`.

### Minor / Latent Notes in `java_anno.blood`
- **Line 70 (`x.box_type_use`)**: Uses `typed == 1`, which is still `-1` when `k.targets & AT_TYPE_USE == 0`. Only reachable on invalid `@Repeatable` pairs (violating JLS §9.6.3 subset rule).
- **Lines 139–147 (`ja_anno_type`)**: Does not verify that resolved `t.r` is an annotation interface.
- **Line 255 (`depth > 20`)**: Prevents infinite recursion on cyclic annotation defaults (JLS §9.6.1), returning `.None`, but does not explicitly report cycles and will also return `.None` for valid nesting deeper than 20 levels.
- **Lines 296–313 (`put_expr`)**: On parse failure (`i != z || stack.len() != 1 || bad changed`), error entries remain appended to `a.c.tree.bad`.

---

## Verified Bugs — `engine/sem/java_const.blood`

### C1. `jk_units` mis-tracks raw backslash parity immediately after `\u005c` (wrong-value / wrong-accept / wrong-reject)
- **Location**: `engine/sem/java_const.blood:347` (`jk_units`)
- **Rule**: JLS §3.3 — A `\` produced by a Unicode escape (`\u005c`) is **not** eligible to begin another Unicode escape, so raw-backslash eligibility resets to 0 immediately after `\u005c`. A subsequent raw `\` is eligible iff preceded by an **even** number of contiguous raw `\` characters.
- **Repro**:
  - Two raw backslashes after `\u005c`: `"\u005c\\u0041"` (chars: `\u005c`, `\`, `\`, `u`, `0`, `0`, `4`, `1`)
  - Three raw backslashes after `\u005c`: `"\u005c\\\u0041"` (chars: `\u005c`, `\`, `\`, `\`, `u`, `0`, `0`, `4`, `1`)
- **Expected**:
  - 2 raw: pos 6 (`\`) is even (eligible, followed by `\`), pos 7 (`\`) is odd (**not** eligible) -> `\u0041` is **not** translated -> illegal escape `\u` (`.Unknown`).
  - 3 raw: pos 6 (`\`) even, pos 7 (`\`) odd, pos 8 (`\`) even (eligible) -> `\u0041` **is** translated to `A` -> `.Str("\\A")`.
- **Actual**: Line 347 pushes one `\` and advances `i` by 1 (to pos 7), flipping the parity of the remaining raw backslashes:
  - 2 raw: decodes `\u0041` to `'A'`, producing `.Str("\\A")` (wrong-accept / wrong-value).
  - 3 raw: pairs pos 7 and pos 8 as `\\` and leaves `u0041` literal, producing `.Str("\\\\u0041")` (wrong-value).
- **Minimal fix**: Delete line 347 completely:
  ```blood
  // Remove:
  // if v == '\\' && i < s.len && s[i] == '\\' && (i + 1 >= s.len || s[i + 1] != 'u') { o.push('\\'); i += 1 }
  ```
  All other cases remain correct: `"\u005c\n"` -> `['\\','\\','n']`, `"\u005c\u006e"` -> `['\\','n']`, `"\u005cu0041"` -> `['\\','u','0','0','4','1']` (illegal `\u`).

### C2. `jk_unescape` accepts `\<LF>` line-continuation escape inside regular string literals (wrong-accept)
- **Location**: `engine/sem/java_const.blood:386` (`jk_unescape`) and `engine/sem/java_const.blood:435` (`jk_quoted`)
- **Rule**: JLS §3.10.5 & §3.10.6 — Line-continuation escape `\<LineTerminator>` is valid only in text blocks, not in regular string literals or character literals.
- **Repro**: Regular string literal containing a backslash immediately followed by a raw newline (e.g., `"a\` + LF + `b"`).
- **Expected**: `.Unknown` (not a valid string literal / constant expression).
- **Actual**: `jk_unescape` hits `else if e == 10 { continue }` and `jk_quoted` returns `.Str("ab")`.
- **Minimal fix**: Add a `block: bool` parameter to `jk_unescape`, pass `true` only from the text-block branch (line 431) and `false` from regular strings (line 435) and chars (line 421), and check `else if block && e == 10 { continue }`.

### C3. `jk_quoted` / `jk_block` accepts malformed text blocks with content or no newline on the opening line (wrong-accept)
- **Location**: `engine/sem/java_const.blood:428-433` (`jk_quoted`) and `engine/sem/java_const.blood:443-448` (`jk_block`)
- **Rule**: JLS §3.10.6 — The opening `"""` delimiter of a text block must be followed by zero or more whitespace characters and a line terminator.
- **Repro**:
  - `""""""` (6 quotes, no line terminator)
  - `"""abc"""` or `"""abc\ndef"""` (non-whitespace on opening line)
- **Expected**: `.Unknown`.
- **Actual**: `jk_quoted` returns `.Str("")` for `""""""` and `"""abc"""`, and `.Str("def")` for `"""abc\ndef"""` (lines 447–448 silently discard everything up to the first line terminator).
- **Minimal fix**: Have `jk_block` return `Option<Vec<u32>>`; require every unit before the first `\n`/`\r` to satisfy `jk_white` and require a line terminator to be present, returning `.None` otherwise.

### C4. Portability caveat: `JConst.int` / `jk_as` relies on host `f64.to_i64()` semantics for `NaN`/`±Inf`/overflow
- **Location**: `engine/sem/java_const.blood:15` (`JConst.int`) and `engine/sem/java_const.blood:37-43` (`jk_as`)
- **Rule**: JLS §5.1.3 — Narrowing floating-point to `int`/`long` maps `NaN` to `0`, values above max to `MAX_VALUE`, and values below min to `MIN_VALUE`; narrowing to `byte`/`short`/`char` narrows to `int` first and then keeps the low 8/16 bits.
- **Note**: Line 41 clamps `v` to `i32` bounds *after* `c.int()` calls `f64.to_i64()`. If Blood's `f64.to_i64()` is saturating (returning `0` on `NaN`, `i64::MIN`/`MAX` on overflow), this is already correct; if it lowers directly to unguarded `fptosi`, `(int) Double.NaN`, `(long) Double.NaN`, `(int) 1e20`, and `(long) 1e20` are wrong/UB. Not verified without running `blood`.
- **Minimal fix**: Guard `NaN` (`x != x`), `>= 9223372036854775808.0`, and `<= -9223372036854775808.0` explicitly before calling `to_i64()`.

---

## False Alarms Checked

- **`engine/sem/java_anno.blood:174` (`replace("$$", ".")`)**: In Blood string literals, `"$$"` is the escaped single `$` (string interpolation escape), matching JVMS binary inner-class names `Outer$Inner`.
- **`engine/sem/java_anno.blood:195, 210` (parenthesized `@Retention((...))` / `@Repeatable((...))`)**: Rejecting parenthesized enum constants and class literals matches JLS §9.7.1.
- **`engine/sem/java_anno.blood:116-117` (`AT_TYPE` on `AT_ANNOTATION_TYPE`, `AT_FIELD` on `AT_ENUM_CONSTANT`)**: Matches JLS §9.6.4.1 (annotation interfaces are type declarations; enum constants are field declarations).
- **`engine/sem/java_anno.blood:114` (`AT_TYPE_USE` on `AT_TYPE`, `AT_ANNOTATION_TYPE`, `AT_TYPE_PARAMETER`)**: Matches JLS §9.6.4.1.
- **`engine/sem/java_anno.blood:60, 124` (`AT_CONSTRUCTOR` with `AT_TYPE_USE`)**: Matches JLS §9.7.4 / JVMS §4.7.20 (type-use annotations on a constructor annotate its result type).
- **`engine/sem/java_anno.blood:125-128` (`AT_METHOD` generic `<@B U> void m()` and `var`)**: Correctly skips `<@B U>` via `past_angles` and returns `Some(false)` for `void` and `var`.
- **`engine/sem/java_anno.blood:150-166` (`ja_anno_kind` recursion on `@Repeatable` / self-meta-annotations)**: `ja_kind_in` does not call `ja_anno_kind`, so no infinite recursion.
- **`engine/sem/java_anno.blood:262` (trailing comma in array initializer `{1,}` and `{,}`)**: Correctly yields `[1]` and `[]` per JLS §9.7.1.
- **`engine/sem/java_anno.blood:273` (nested annotation `keep: k.keep` with `args` always parsed)**: Correct per JLS §9.6.4.2 / JVMS §4.7.16 (a nested annotation inside a retained outer annotation is stored regardless of the nested annotation's own retention).
- **`engine/sem/java_anno.blood:275-281` (`null` on primitive / `String` elements)**: `jattr_const` returns `.None` for `KW_NULL`, so `ja_anno_value` returns `.None`.
- **`engine/sem/java_const.blood:54` (unpaired surrogate `char` in string concatenation)**: Returns `.None` -> `.Unknown` safely rather than emitting invalid UTF-8.
- **`engine/sem/java_const.blood:107` (`jk_float_text` scientific threshold `e > -3 && e <= 7`)**: Since `e` represents `0.ds * 10^e` (`e_sci = e - 1`), this matches Java's `10^-3 <= |m| < 10^7` rule exactly.
- **`engine/sem/java_const.blood:133-141` (`jk_un` wrapping and promotion)**: `-Integer.MIN_VALUE`, `-Long.MIN_VALUE`, `~byte`, `+char`, `-0.0`, and NaN canonicalization are all exact under `@overflow(wrap)`.
- **`engine/sem/java_const.blood:147` (`false && non_const`, `true || non_const`, `"a" + null`)**: Returning `.None` when either operand is `.None` matches JLS §15.29.
- **`engine/sem/java_const.blood:162-171` (shifts)**: Masks by `63` for `long` and `31` for `int`, handles mixed shift-distance rank, and masks `v & 0xffffffff` for `int >>>`.
- **`engine/sem/java_const.blood:177` (`float` vs `int` / `double` vs `long` comparison)**: Matches JLS §5.6 binary numeric promotion.
- **`engine/sem/java_const.blood:192-195` (integer `/`, `%`)**: Returns `.None` on `y == 0` (JLS §15.29); avoids `MIN_VALUE / -1` and `MIN_VALUE % -1` traps under `@overflow(wrap)`.
- **`engine/sem/java_const.blood:201-219` (`jk_rem`)**: Exact IEEE 754 truncating remainder including negative zero sign, subnormal divisor, `Inf`/`NaN`, and `b == ±0.0`.
- **`engine/sem/java_const.blood:222-241` (`jk_cond`)**: Matches JLS §15.25.2 numeric conditional promotion (including `byte`/`short` -> `short`, `int` constant narrowing into `byte`/`short`/`char`, and rejecting mixed `String`/numeric).
- **`engine/sem/java_const.blood:287-326` (`jk_hex_real`)**: Single rounding, ties-to-even, subnormal scaling, carry-into-exponent, and overflow to `Inf` are all exact.
- **`engine/sem/java_const.blood:418-423` (`jk_char` with `'\uD800'`)**: Unpaired surrogates are legal `char` literals in Java.
- **`engine/sem/java_const.blood:408-412` (`jk_string` surrogate pair)**: Combines valid UTF-16 surrogate pairs into 4-byte UTF-8 and rejects unpaired surrogates.
