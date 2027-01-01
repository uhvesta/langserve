# Java Constant Expression Audit (`engine/sem/java_const.blood`)

Audit of `engine/sem/java_const.blood` and closely related constant-evaluation helpers in `engine/sem/java_attr.blood` (plus read-only cross-checks against `engine/sem/java_check.blood`, `engine/sem/java_ex.blood`, and `engine/sem/java_anno.blood`) against the Java Language Specification:

- **JLS §15.29** — Constant Expressions
- **JLS §4.12.4** — `final` Variables (constant variables)
- **JLS §3.3, §3.10** — Unicode Escapes & Literals (integer, floating-point, character, string, text blocks, escape sequences)
- **JLS §5.1.2, §5.1.3, §5.1.11, §5.2, §5.5, §5.6** — Widening, Narrowing, String, Assignment, Casting, and Numeric Promotion Conversions
- **JLS §15.17, §15.18, §15.19, §15.23, §15.24, §15.25** — Arithmetic, Shift, Conditional-AND/OR, and Conditional (`?:`) Operators

Baseline branch: `main` (`6bcdb06d`). Overlap checked against `fix/3e-ls-anno-const-fix` (`aa280f9a`), which modified `engine/sem/java_const.blood` (items C1–C3) and `engine/sem/java_anno.blood` (adding `Q.ja_const_assign`).

> **Note:** Pure-authoring audit performed strictly against JLS specifications, public Javadoc, and repository source. No external compiler implementations were consulted.

---

## Summary Table

| ID | Severity | Location | Issue | `aa280f9a` Overlap |
| --- | --- | --- | --- | --- |
| H1 | High | `engine/sem/java_const.blood:250-283` (`jk_number`) | Missing integer literal overflow check (accepts `2147483648`, `9223372036854775808L`, `0x1_0000_0000`, etc.) | No |
| H2 | High | `engine/sem/java_const.blood:15,37-43` (`JConst.int`, `jk_as`) | Unguarded `f64.to_i64()` on `NaN`, `±Infinity`, and out-of-range floats | No |
| H3 | High | `engine/sem/java_attr.blood:1481-1493` (`Q.ja_init`) | Uses casting conversion (`Q.ja_const_as`) instead of assignment conversion | Partial (`aa280f9a` fixed `java_anno.blood:278` only) |
| H4 | High | `engine/sem/java_const.blood:347` (`jk_units`) | Double-pushes backslash after `\u005c` followed by `\` (corrupts `"\u005c\n"`) | Yes — fixed in `aa280f9a` (C1) |
| H5 | High | `engine/sem/java_const.blood:386` (`jk_unescape`) | Allows text-block line continuation `\<LF>` in regular string/char literals | Yes — fixed in `aa280f9a` (C2) |
| H6 | High | `engine/sem/java_const.blood:443-474` (`jk_block`) | Accepts non-whitespace on opening line and text blocks without line terminator | Yes — fixed in `aa280f9a` (C3) |
| H7 | High | `engine/sem/java_const.blood:256-257,271-273` (`jk_number`) | Empty hex/binary long literals (`0xL`, `0bL`) return `.Long(0)` | No |
| H8 | High | `engine/sem/java_const.blood:300-306` (`jk_hex_real`) | Missing validation for empty/invalid hex float exponents, empty significand, extra dots | No |
| M1 | Med | `engine/sem/java_const.blood:147,222-227`; `engine/sem/java_attr.blood:1425-1435` (`jk_bin`, `jk_cond`, `Q.ja_const`) | Eager evaluation rejects valid `true ? 1 : 1/0`, `false ? 1/0 : 2`, `false && (1/0 == 0)`, `true || (1/0 == 0)` | No |
| M2 | Med | `engine/sem/java_attr.blood:1402-1410,1513-1529` (`Q.jattr_const`, `Q.jattr_field_const`) | Cyclic `static final` / `final` constants return and cache `.Unknown` instead of `.None` | No |
| M3 | Med | `engine/sem/java_const.blood:54,402-416` (`jk_text`, `jk_string`) | UTF-8 `str` representation cannot hold lone surrogates, breaking `"\ud800" + "\udc00"` | No |
| M4 | Med | `engine/sem/java_const.blood:55-56,63-74` (`jk_text`, `jk_tiny`) | Subnormal formatting heuristic follows pre-JDK-19 rules and only checks lowercase `'e'` | No |
| M5 | Med | `engine/sem/java_const.blood:329-364,418-437` (`jk_units`, `jk_char`, `jk_quoted`) | Does not reject post-Unicode-translation raw CR/LF, quotes, or trailing backslash | No |
| L1 | Low | `engine/sem/java_const.blood:251-253` (`jk_number`) | Unconditional underscore stripping accepts illegal underscore placement | No |
| L2 | Low | `engine/sem/java_const.blood:82-83` (`jk_float_text`) | Case-sensitive `'i'` / `'N'` checks and implicit host float-to-string assumptions | No |
| L3 | Low | `engine/sem/java_const.blood:355-362` (`jk_units`); `engine/sem/java_attr.blood:1569-1592` (`ja_from_mutf8`) | Incomplete UTF-8 / Modified UTF-8 lead and continuation byte validation | No |
| L4 | Low | `engine/sem/java_attr.blood:1402-1545` (`Q.jattr_const`, `Q.ja_field`, `Q.ja_other`) | No cross-field recursion depth guard (`ja_enter` resets `q.depth`); cross-file re-entry overwrites `others[file]` | No |
| L5 | Low | `engine/sem/java_attr.blood:1549-1566` (`Q.ja_class_const`) | Class-file `ConstantValue` floats/doubles do not canonicalize NaN bits | No |

---

## High-Severity Findings (Wrong Value / Wrongly Accepted)

### H1 — Missing integer literal overflow check in `jk_number`
- **Function / Range:** `jk_number` (`engine/sem/java_const.blood:250-283`, specifically lines 274-282)
- **JLS Citation:** JLS §3.10.1 (Integer Literals)
- **Reproducer:**
  ```java
  class T {
      static final int A = 2147483648;                  // illegal unless immediately negated
      static final int B = 0x1_0000_0000;               // exceeds 32 bits
      static final long C = 9223372036854775808L;       // illegal unless immediately negated
      static final long D = 0x1_0000_0000_0000_0000L;   // exceeds 64 bits
      static final long E = 99999999999999999999999L;   // exceeds 64 bits
  }
  ```
- **Expected vs Actual:**
  - *Expected:* Decimal `int` literals are bounded by `2147483647` (or `2147483648` only when immediately preceded by unary `-`); decimal `long` literals by `9223372036854775807L` (or `9223372036854775808L` only when immediately preceded by unary `-`); hex/octal/binary literals by `0xffffffff` (`int`) and `0xffffffffffffffffL` (`long`). Out-of-range literals should return `.Unknown` (or `.None` so callers reject them as illegal).
  - *Actual:* Under `@overflow(wrap)`, `v = v * radix + d` wraps silently modulo `2^64` and `v.to_i64().to_i32()` truncates silently to 32 bits, producing `.Int(0)`, `.Int(-2147483648)`, `.Long(0)`, etc.
- **Minimal Fix:** Check `v > (u64_max - d) / radix` before multiplying/adding, check `v <= 0xffffffff` for non-decimal `int`, and handle the decimal `2^31` / `2^63` boundary in `jk_un` (or pass a `negated: bool` flag from `Q.ja_const` when `J_UN(MINUS)` directly wraps `J_LIT`).

### H2 — Unguarded float/double-to-integer narrowing in `JConst.int` / `jk_as`
- **Function / Range:** `JConst.int` (`engine/sem/java_const.blood:15`) and `jk_as` (`engine/sem/java_const.blood:37-43`)
- **JLS Citation:** JLS §5.1.3 (Narrowing Primitive Conversion)
- **Reproducer:**
  ```java
  class T {
      static final int  A = (int)  (0.0 / 0.0);    // expected 0
      static final int  B = (int)  (1.0 / 0.0);    // expected Integer.MAX_VALUE (2147483647)
      static final int  C = (int)  1e20;           // expected Integer.MAX_VALUE (2147483647)
      static final int  D = (int)  (-1.0 / 0.0);   // expected Integer.MIN_VALUE (-2147483648)
      static final long E = (long) (0.0 / 0.0);    // expected 0L
      static final long F = (long) (1.0 / 0.0);    // expected Long.MAX_VALUE
      static final long G = (long) 1e30;           // expected Long.MAX_VALUE
      static final byte H = (byte) 1e20;           // expected (byte) Integer.MAX_VALUE == -1
      static final char I = (char) (-1.0 / 0.0);   // expected (char) Integer.MIN_VALUE == 0
  }
  ```
- **Expected vs Actual:**
  - *Expected:* Converting floating-point `NaN` to `int` or `long` yields `0`. Values larger than `MAX_VALUE` clamp to `MAX_VALUE`; values smaller than `MIN_VALUE` clamp to `MIN_VALUE`. Converting to `byte`/`short`/`char` narrows to `int` first (with `NaN → 0` and clamping), then truncates.
  - *Actual:* `JConst.int` calls `f32.from_bits(b).to_f64().to_i64()` and `f64.from_bits(b).to_i64()` with no explicit `NaN` or range guards. On backends where `to_i64()` lowers to raw `fptosi` (producing `i64::MIN` / `0x8000_0000_0000_0000` on x86-64 for `NaN`, `+Inf`, and `+1e20`), `jk_as` line 41 (`else if v < -2147483648 { v = -2147483648 }`) turns `NaN`, `+Inf`, and `+1e20` into `Integer.MIN_VALUE` (and `(byte) 1e20` into `0` instead of `-1`), and `(long)` yields undefined/wrong values.
- **Minimal Fix:** Add explicit helper functions for `f64 -> i32` and `f64 -> i64`:
  - `if x != x { 0 } else if x >= 2147483647.0f64 { 2147483647 } else if x <= -2147483648.0f64 { -2147483648 } else { x.to_i64().to_i32() }`
  - `if x != x { 0 } else if x >= 9223372036854775808.0f64 { 9223372036854775807 } else if x <= -9223372036854775808.0f64 { -9223372036854775807 - 1 } else { x.to_i64() }`
  (Note: `Long.MAX_VALUE` is not exactly representable in `f64`; the threshold `2^63 = 9223372036854775808.0` is exact, and every finite `f64` strictly below it is `<= 9223372036854774784.0 < Long.MAX_VALUE`.)

### H3 — `Q.ja_init` applies casting conversion instead of assignment conversion
- **Function / Range:** `Q.ja_init` (`engine/sem/java_attr.blood:1481-1493`, specifically line 1492)
- **JLS Citation:** JLS §4.12.4 (`final` Constant Variables), §5.2 (Assignment Contexts)
- **Reproducer:**
  ```java
  class T {
      static final byte  B = 200;     // illegal: out of range for byte
      static final short S = 40000;   // illegal: out of range for short
      static final char  C = -1;      // illegal: out of range for char
      static final int   I = 1L;      // illegal: long -> int narrowing
      static final int   J = 1.5;     // illegal: double -> int narrowing
      static final float F = 1.5;     // illegal: double -> float narrowing
  }
  ```
- **Expected vs Actual:**
  - *Expected:* Only widening primitive conversions, identity conversions, or narrowing of constant `byte`/`short`/`char`/`int` expressions whose value is representable in `byte`/`short`/`char` are permitted (JLS §5.2). Illegal initializers should yield `.None`.
  - *Actual:* `Q.ja_init` delegates to `q.ja_const_as(x, t)` (`jk_as`), which performs casting conversion (JLS §5.5), silently producing `.Byte(-56)`, `.Short(-25536)`, `.Char(65535)`, `.Int(1)`, `.Int(1)`, and `.Float(1.5f)`.
- **Minimal Fix:** Move/reuse the assignment-compatibility helper `Q.ja_const_assign` in `java_attr.blood` and call it from `Q.ja_init` line 1492 instead of `Q.ja_const_as`.
- **Overlap with `aa280f9a`:** `fix/3e-ls-anno-const-fix` (`aa280f9a`) added `Q.ja_const_assign` in `engine/sem/java_anno.blood` and updated line 278 there, leaving `engine/sem/java_attr.blood:1492` unfixed.

### H4 — `jk_units` double-pushes backslash after `\u005c`
- **Function / Range:** `jk_units` (`engine/sem/java_const.blood:346-347`)
- **JLS Citation:** JLS §3.3 (Unicode Escapes)
- **Reproducer:**
  ```java
  class T {
      static final String S = "\u005c\n"; // expected 1-char newline "\n"
  }
  ```
- **Expected vs Actual:**
  - *Expected:* `\u005c` translates to `\` during lexical translation (step 1), forming `\n`, which unescapes to a single LF (`10`).
  - *Actual:* Line 347 sees `v == '\\'` followed by `\` and `'n'` (not `'u'`), pushes a second `'\\'`, and advances past the literal backslash. `jk_units` yields `['\\', '\\', 'n']`, which `jk_unescape` turns into the 2-char string `"\\n"`.
- **Minimal Fix:** Remove line 347.
- **Overlap with `aa280f9a`:** **Already fixed** in `fix/3e-ls-anno-const-fix` (`aa280f9a`, C1).

### H5 — `jk_unescape` allows `\<LF>` line continuation outside text blocks
- **Function / Range:** `jk_unescape` (`engine/sem/java_const.blood:367-390`, line 386)
- **JLS Citation:** JLS §3.10.6 (Text Blocks), §3.10.7 (Escape Sequences)
- **Reproducer:**
  ```java
  class T {
      static final String S = "a\
  b"; // illegal in a regular string literal
  }
  ```
- **Expected vs Actual:**
  - *Expected:* `\<LF>` is only a valid escape sequence inside text blocks. In regular string or character literals it must be rejected (`.None` → `.Unknown`).
  - *Actual:* `else if e == 10 { continue }` runs unconditionally for `jk_char` and regular strings in `jk_quoted`.
- **Minimal Fix:** Pass a `block: bool` flag into `jk_unescape` and guard line 386 with `block && e == 10`.
- **Overlap with `aa280f9a`:** **Already fixed** in `fix/3e-ls-anno-const-fix` (`aa280f9a`, C2).

### H6 — `jk_block` accepts invalid text-block opening lines
- **Function / Range:** `jk_block` (`engine/sem/java_const.blood:443-474`, lines 447-448)
- **JLS Citation:** JLS §3.10.6 (Text Blocks)
- **Reproducer:**
  ```java
  class T {
      static final String A = """abc
          """; // illegal: non-whitespace before first line terminator
      static final String B = """abc"""; // illegal: no line terminator after opening """
  }
  ```
- **Expected vs Actual:**
  - *Expected:* Opening `"""` must be followed by zero or more whitespace characters and then a line terminator. Invalid text blocks must return `.Unknown`.
  - *Actual:* Lines 447-448 skip arbitrary characters up to the first CR/LF (or end of input) and silently return a string.
- **Minimal Fix:** Return `Option<Vec<u32>>`; require `jk_white(u[i])` before the first line terminator and return `.None` if no line terminator is found.
- **Overlap with `aa280f9a`:** **Already fixed** in `fix/3e-ls-anno-const-fix` (`aa280f9a`, C3).

### H7 — Empty hex/binary `long` literals (`0xL`, `0bL`) return `.Long(0)`
- **Function / Range:** `jk_number` (`engine/sem/java_const.blood:256-257, 271-282`)
- **JLS Citation:** JLS §3.10.1 (Integer Literals)
- **Reproducer:**
  ```java
  class T {
      static final long A = 0xL; // illegal: no hex digits
      static final long B = 0bL; // illegal: no binary digits
  }
  ```
- **Expected vs Actual:**
  - *Expected:* `.Unknown` (invalid literal).
  - *Actual:* `n` is `3` (`> 2`), so `hex` or `bin` is set to `true`. Line 272 decrements `n` to `2`. Then `i` is `2`, so `while i < n` executes 0 times and line 282 returns `.Long(0)`.
- **Minimal Fix:** After `if long { n -= 1 }`, return `.Unknown` if `i >= n`.

### H8 — `jk_hex_real` lacks validation for exponent digits, empty significand, and extra dots
- **Function / Range:** `jk_hex_real` (`engine/sem/java_const.blood:287-307`)
- **JLS Citation:** JLS §3.10.2 (Floating-Point Literals)
- **Reproducer:**
  ```java
  class T {
      static final double A = 0x1p;      // illegal: missing exponent digits
      static final double B = 0x1p+;     // illegal: missing exponent digits
      static final double C = 0x1p2L;    // illegal: non-digit in exponent
      static final double D = 0x.p0;     // illegal: no significand digits
      static final double E = 0x1.2.3p0; // illegal: multiple decimal points
  }
  ```
- **Expected vs Actual:**
  - *Expected:* All return `.Unknown`.
  - *Actual:*
    - `0x1p`, `0x1p+`, `0x1p-`, `0x1pf`, `0x1p+d`: loop at line 305 executes 0 times, `x` stays `0`, returning `.Double(1.0)` / `.Float(1.0f)`.
    - `0x1p2L` / `0x1p2x`: line 305 computes `(s[i] - '0').to_i64()` with no digit check, corrupting the exponent (`'L' - '0' == 28`, producing `0x1p48`).
    - `0x.p0`: `m` stays `0`, line 307 returns `.Double(0.0)`.
    - `0x1.2.3p0`: line 296 sets `point = true` repeatedly without rejecting a second `'.'`.
- **Minimal Fix:** Track `seen_sig: bool` (reject if `!seen_sig`) and reject if `point` is already `true`. After `'p'` and optional sign, require at least one ASCII digit `'0'..'9'` and return `.Unknown` on any non-digit byte.

---

## Medium-Severity Findings (Wrongly Rejected / Subtle Mismatch)

### M1 — Eager evaluation rejects valid conditional and short-circuit constant expressions
- **Function / Range:** `jk_bin` (`engine/sem/java_const.blood:147, 156-158`), `jk_cond` (`engine/sem/java_const.blood:222-227`), and `Q.ja_const` (`engine/sem/java_attr.blood:1425-1435`)
- **JLS Citation:** JLS §15.29 (Constant Expressions), §15.25 (Conditional Operator `?:`), §15.23 (`&&`), §15.24 (`||`)
- **Reproducer:**
  ```java
  class T {
      static final int     A = true  ? 1     : 1 / 0;        // valid constant: 1
      static final int     B = false ? 1 / 0 : 2;            // valid constant: 2
      static final boolean C = false && (1 / 0 == 0);        // valid constant: false
      static final boolean D = true  || (1 / 0 == 0);        // valid constant: true
      static final int     E = true  ? (byte) 1 : 1 / 0;     // valid constant: (int) 1
  }
  ```
- **Expected vs Actual:**
  - *Expected:* Because the untaken branch / short-circuited RHS is composed only of constant-expression constructs and is never evaluated, these expressions do not complete abruptly and are valid constant expressions. Note: `true ? 1 : nonConstMethod()` and `false && nonConstMethod()` must still be rejected as `.None` because a method invocation violates JLS §15.29 syntactically.
  - *Actual:* `Q.ja_const` eagerly evaluates both operands of `J_BIN` and all three operands of `J_COND`. Because `1 / 0` returns `.None`, `jk_bin` line 147 and `jk_cond` line 223 return `.None`, wrongly rejecting `A`–`E`.
- **Minimal Fix:** Distinguish syntactic non-constant from abrupt completion (e.g., an internal `JConst.Abrupt` or boolean flag). For `false && rhs` / `true || rhs`, allow `Abrupt` on RHS and return `.Bool(false)` / `.Bool(true)`. For `c ? a : b`, allow `Abrupt` on the untaken branch while still obtaining its static type (so `true ? (byte) 1 : 1 / 0` still promotes to `.Int(1)` per JLS §15.25.2).

### M2 — Cyclic `static final` / `final` constants return and cache `.Unknown` instead of `.None`
- **Function / Range:** `Q.jattr_const` (`engine/sem/java_attr.blood:1402-1410`) and `Q.jattr_field_const` (`engine/sem/java_attr.blood:1513-1529`)
- **JLS Citation:** JLS §4.12.4 (`final` Constant Variables), §15.29 (Constant Expressions)
- **Reproducer:**
  ```java
  class A {
      static final int X = Y + 1;
      static final int Y = X + 1;
      static final int Z = A.Z + 1;
  }
  ```
  (Same issue for cross-file cycles `A.X = B.Y + 1; B.Y = A.X + 1;` and self-referential locals `final int x = x;`.)
- **Expected vs Actual:**
  - *Expected:* Cyclic initializers are not constant expressions and should resolve to `.None`.
  - *Actual:* Both `a.konst.insert(id, .Unknown)` (line 1405) and `q.jt.fconst.insert(r, .Unknown)` (line 1519) seed cycles with `.Unknown`, which then propagates through `jk_bin`/`jk_cond` and gets cached permanently when `q.missed == missed`. Downstream in `engine/sem/java_attr.blood:445`, `.Unknown` maps to `INTO_WHO`, treating cyclic non-constants as potentially fitting `byte`/`short`/`char` in conditional/switch typing.
- **Minimal Fix:** Track active evaluation nodes in a separate `visiting` set (or sentinel variant) so a detected cycle returns `.None` rather than `.Unknown` (while preserving `.Unknown` for genuinely unresolved symbols/missing files).

### M3 — UTF-8 `str` storage drops lone UTF-16 surrogates (breaks valid concatenation `"\ud800" + "\udc00"`)
- **Function / Range:** `jk_text` (`engine/sem/java_const.blood:54`) and `jk_string` (`engine/sem/java_const.blood:402-416`)
- **JLS Citation:** JLS §3.10.5 (String Literals), §15.18.1 (String Concatenation Operator `+`), §15.29
- **Reproducer:**
  ```java
  class T {
      static final String A = "\ud800";            // valid constant in Java
      static final String B = "\ud800" + "\udc00"; // valid constant equal to "\uD800\uDC00" (U+10000)
      static final String C = '\ud800' + "";       // valid constant
  }
  ```
- **Expected vs Actual:**
  - *Expected:* Java `String` constants are sequences of UTF-16 code units, so `A`, `B`, and `C` are valid constant expressions (`"\ud800" + "\udc00"` equals `"\ud800\udc00"`).
  - *Actual:* A single literal containing a paired surrogate (`"\ud800\udc00"`) works (`jk_string` lines 408-412 combine it to `U+10000`), but lone surrogates in `"\ud800"`, `"\udc00"`, and `'\ud800' + ""` cannot be encoded in UTF-8 `str` and return `.Unknown`. Consequently `B` also returns `.Unknown`.
- **Minimal Fix:** If exact UTF-16 semantics are needed (e.g., for `switch` duplicate-label checks or annotation values), represent `JConst.Str` as UTF-16 (`Vec<u16>`) or WTF-8 internally, encoding to UTF-8 only at display boundaries. Otherwise document `.Unknown` as an intentional UTF-8 limitation.

### M4 — Subnormal float/double string formatting heuristic uses pre-JDK-19 rules
- **Function / Range:** `jk_text` (`engine/sem/java_const.blood:55-56`) and `jk_tiny` (`engine/sem/java_const.blood:63-74`)
- **JLS Citation:** JLS §5.1.11 (String Conversion), public Javadoc for `Float.toString(float)` and `Double.toString(double)`
- **Reproducer:**
  ```java
  class T {
      static final String F = "" + (7 * Float.MIN_VALUE);  // 9.8E-45 (JDK <=18) vs 1.0E-44 (JDK 19+)
      static final String D = "" + (2 * Double.MIN_VALUE); // 9.9E-324 (JDK <=18) vs 1.0E-323 (JDK 19+)
  }
  ```
- **Expected vs Actual:**
  - *Expected:* Matches the target JDK release's `Float.toString` / `Double.toString` contract (JDK 19+ switched to the shortest representation with ties-to-even).
  - *Actual:* `jk_tiny` overrides single-digit subnormal outputs for `k <= 20` with the 2-digit rounded value from pre-JDK-19 rules. Additionally, line 66 stops scanning only at lowercase `'e'`, not `'E'`.
- **Minimal Fix:** Align `jk_tiny` with the intended JDK release (or guard by target release), and check `b == 'e' || b == 'E'` on line 66.

### M5 — Post-Unicode-translation invalid raw characters not rejected in `jk_char` / `jk_quoted`
- **Function / Range:** `jk_units` (`engine/sem/java_const.blood:329-364`), `jk_char` (`engine/sem/java_const.blood:418-423`), `jk_quoted` (`engine/sem/java_const.blood:426-437`)
- **JLS Citation:** JLS §3.3, §3.10.4 (Character Literals), §3.10.5 (String Literals)
- **Reproducer:**
  ```java
  class T {
      static final char   A = '\u000a'; // illegal: translates to raw LF inside char literal
      static final char   B = '\u0027'; // illegal: translates to '''
      static final String C = "\u0022"; // illegal: translates to """
      static final String D = "\u000d"; // illegal: translates to raw CR inside string literal
  }
  ```
- **Expected vs Actual:**
  - *Expected:* Invalid literals should return `.Unknown` (assuming lexer passed them through).
  - *Actual:* `jk_units` translates `\uXXXX` and passes raw `10`, `13`, `'`, `"` straight into `jk_unescape`, returning `.Char(10)`, `.Char(39)`, `.Str("\"")`, `.Str("\r")`.
- **Minimal Fix:** In `jk_char` and non-block `jk_quoted`, reject unescaped `10`/`13` (and delimiter characters produced directly by `\uXXXX`) before unescaping — or rely on lexer rejection and document the precondition on `jk_char`/`jk_quoted`.

---

## Low-Severity Findings (Edge Cases / Cleanup)

### L1 — Unconditional underscore stripping in `jk_number`
- **Function / Range:** `jk_number` (`engine/sem/java_const.blood:251-253`)
- **JLS Citation:** JLS §3.10.1, §3.10.2
- **Reproducer:** `1_`, `_1`, `0x_1`, `0b_1`, `1_.0`, `1._0`, `1e_2`, `1e+_2`, `1.0_f`, `0x1._8p3`, `0x1p_2`
- **Expected vs Actual:** `jk_number` accepts all of these as valid constants because line 253 strips every `'_'`. (Note: `engine/sem/java_check.blood:3240-3258` separately diagnoses illegal underscores during checking, so impact is limited to direct callers of `jk_number` / `jattr_const`.)
- **Minimal Fix:** Validate underscore adjacency (between digits of the active radix only) before stripping, or document that `jk_number` assumes pre-validated tokens.

### L2 — `jk_float_text` case sensitivity and host float-formatting assumptions
- **Function / Range:** `jk_float_text` (`engine/sem/java_const.blood:77-122`, lines 82-83)
- **JLS Citation:** JLS §5.1.11, public Javadoc for `Float.toString` / `Double.toString`
- **Details:**
  - Line 82 checks only lowercase `'i'` (for `"inf"` / `"-inf"`) and line 83 checks only uppercase `'N'` (for `"NaN"`). If host `"$x"` ever emitted `"Inf"` or `"nan"`, both would fall through and produce `"0.0"`.
  - Line 55 relies on Blood's `"$x"` for `f32` emitting the shortest `f32` representation (not widened `f64` digits, which would turn `0.1f` into `"0.10000000149011612"`).
- **Minimal Fix:** Match `b[i] | 32 == 'i'` and `b[i] | 32 == 'n'` on lines 82-83.

### L3 — Incomplete UTF-8 / Modified UTF-8 byte validation
- **Function / Range:** `jk_units` (`engine/sem/java_const.blood:355-362`) and `ja_from_mutf8` (`engine/sem/java_attr.blood:1569-1592`, lines 1575-1577)
- **JLS / JVMS Citation:** JLS §3.10.5; JVMS §4.4.7 (Modified UTF-8)
- **Details:** `jk_units` does not reject `c >= 0xf8`, overlong encodings, or non-continuation bytes (`(b & 0xc0) != 0x80`). `ja_from_mutf8` enters its 3-byte branch via `else if i + 2 < b.len` without verifying `(c & 0xf0) == 0xe0` or continuation bits.
- **Minimal Fix:** Add lead-byte mask checks and continuation-byte checks (`b & 0xc0 == 0x80`) in both loops.

### L4 — No cross-field recursion depth guard and `others` pool overwrite on re-entry
- **Function / Range:** `Q.jattr_const` (`engine/sem/java_attr.blood:1402-1410`), `Q.ja_field` (`engine/sem/java_attr.blood:1505-1510`), `Q.jattr_field_const` (`engine/sem/java_attr.blood:1513-1529`), `Q.ja_other` (`engine/sem/java_attr.blood:1532-1538`)
- **Details:**
  - `Q.ja_enter` (`engine/sem/java_attr.blood:99-104`) calls `q.jc_fresh()`, which resets `q.depth = 0`, so long non-cyclic chains (`F0 = 1; F1 = F0 + 1; ...`) have no depth limit in `jattr_const`.
  - During cross-file evaluation `A.X -> B.Y -> A.Z`, `A` is removed from `q.jt.others` while `A.X` is in flight. `ja_other(A)` opens a fresh `JAttr` for `A.Z`, writes it to `q.jt.others[A]`, and `A.X` overwrites it on return, discarding memoized entries from `A.Z` (and re-parsing `A`).
- **Minimal Fix:** Pass an explicit `depth: u32` parameter through `jattr_const` / `ja_field` (returning `.Unknown` above a cap).

### L5 — Class-file `ConstantValue` floats/doubles do not canonicalize NaN
- **Function / Range:** `Q.ja_class_const` (`engine/sem/java_attr.blood:1549-1566`, lines 1558-1559)
- **Details:** Returns raw `.Float(n.to_u32())` and `.Double(n)`. Arithmetic operations in `java_const.blood` canonicalize NaN via `jk_f32`/`jk_f64` (`0x7fc00000` / `0x7ff8000000000000`). If equality on `JConst` compares bit patterns, a non-canonical NaN from a class file could compare unequal to `jk_f64(NaN)`.
- **Minimal Fix:** Route lines 1558-1559 through `jk_f32(f32.from_bits(...))` / `jk_f64(f64.from_bits(...))`.

---

## Read-Only Cross-File Divergence Notes (Outside `java_const.blood`)

While auditing callers, the following divergences in the older duplicate evaluators were observed and are listed for tracking:

- **`engine/sem/java_check.blood:299-300` (`Q.jc_const_in`)**: Slices only the first token `t.at..t.end` instead of `n.a..n.b`, so multi-token float literals (`5.f`, `5.d`) are parsed as `int` `5` via `int_value` (`engine/sem/java_tree.blood:541,548` produces multi-token `J_LIT` nodes; `java_attr.blood:1417` slices the full span).
- **`engine/sem/java_check.blood:360-367` (`Q.jc_const_in`)**: `J_COND` returns the selected arm directly without binary numeric promotion (e.g., `true ? 1 : 2L` yields `int`, `true ? 1 : 2.0` yields `int`, `true ? 1 : "a"` yields `int`).
- **`engine/sem/java_check.blood:403-410` (`Q.jc_const_in`)**: Does not reject mismatched types on shift/boolean operators (`true << 1`), returns `V_WHO` for `long >>> n`, and rejects abrupt untaken branches.
- **`engine/sem/java_check.blood:196-242` (`int_value`, `char_value`)**: `int_value` checks `u64` overflow but accepts standalone `2147483648` / `9223372036854775808L` and out-of-range non-decimal `int` literals (`0x1_0000_0000` wraps to `0`). `char_value` rejects non-ASCII chars, multi-digit octal escapes, and `\uuuuXXXX`.
- **`engine/sem/java_ex.blood:884-982` (`java_eval_const_int`)**: Duplicates literal parsing independently of `jk_number`/`jk_char`, does not distinguish `L` suffix or floating literals, and stops at `val > 2147483648` without exact `int`/`long` bounds.

---

## Verified-Correct Areas

To prevent regressions and false positives during follow-up fixes, the following areas were traced and confirmed accurate against the JLS:

- **Shift masking (`jk_bin` lines 162-171, JLS §15.19):** Masks by `& 63` when LHS is `long` (`ra == 2`) and `& 31` when LHS is `int`/`byte`/`short`/`char` (`ra == 1`), regardless of RHS width (e.g., `1 << 33L` shifts by `1`). Unsigned right shift `>>>` properly masks `(v & 0xffffffff) >> s` for `int` and uses `v.to_u64() >> s.to_u64()` for `long`.
- **Integer division/remainder by zero & `MIN_VALUE / -1` (`jk_bin` lines 191-196, JLS §15.17.2, §15.17.3):** Returns `.None` on integer `/ 0` and `% 0`. Handles `Integer.MIN_VALUE / -1 → Integer.MIN_VALUE`, `Long.MIN_VALUE / -1 → Long.MIN_VALUE`, and `MIN_VALUE % -1 → 0` without host trap.
- **Integer wrapping arithmetic (`jk_un`, `jk_bin`, `@overflow(wrap)`):** `byte`/`short`/`char` promote to `int` on unary `+`/`-`/`~` and binary arithmetic; `int` and `long` wrap in two's complement.
- **Floating-point special values (`jk_f32`, `jk_f64`, `jk_un`, `jk_bin` lines 21-23, 139-140, 174-188):** Canonicalizes NaN; preserves `-0.0` vs `+0.0` across unary `-`/`+`, arithmetic, and formatting; evaluates `1.0 / 0.0 → +Infinity`, `0.0 / 0.0 → NaN`, `-0.0 == +0.0 → true`, `NaN == NaN → false`, `NaN != NaN → true`. Binary numeric promotion compares `int` and `float` as `float` (`16777217 == 16777216.0f → true`).
- **Floating-point remainder (`jk_rem` lines 200-219, JLS §15.17.3):** Exact bit-level truncating remainder preserving dividend sign (`-1.0 % 1.0 → -0.0`), handling `NaN`, `±Infinity`, `b == 0.0`, subnormal operands (no `u64` overflow since `ma < mb < 2^53`), and exact `float` conversion (no double rounding).
- **Ternary numeric promotion (`jk_cond` lines 228-241, JLS §15.25.2):** `true ? 1 : 2.0 → .Double(1.0)`, `true ? (byte) 1 : 100 → .Byte(1)`, `true ? (byte) 1 : 200 → .Int(1)`, `true ? (byte) 1 : (short) 2 → .Short(1)`, `true ? (byte) 1 : (char) 2 → .Int(1)`, and `true ? "a" : 1 → .None`.
- **`null` in string concatenation (`ja_const:1421`, `jk_bin:147`, `jk_text:57`, JLS §15.29):** Correctly rejects `"" + null` as `.None` (`null` is not a constant expression per JLS §15.29).
- **String concatenation of primitives and `\u0000` (`jk_text:49-59`, `jk_string:402-416`, `ja_from_mutf8:1575`):** Handles `boolean` (`"true"`/`"false"`), non-surrogate `char`, integers, paired UTF-16 surrogates inside a single literal (`"\ud800\udc00"` → `U+10000`), and `\u0000` (including Modified UTF-8 `C0 80`).
- **Float threshold formatting (`jk_float_text:107`):** `e > -3 && e <= 7` matches Java's `[10^-3, 10^7)` plain-vs-scientific notation cutoff.
- **Hex float rounding (`jk_hex_real:308-325`):** For syntactically valid hex floats, `m >> 59 == 0` avoids `u64` overflow, sticky bit `rest` is tracked, subnormal/normal transitions and `keep == 0` (`0x1p-1075`, `0x1p-150f`) round to nearest, ties to even, and carries into the exponent / `Infinity` cleanly.
