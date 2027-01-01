# Validation Round 1 Root Causes: `jetty` and `protobuf`

Baseline branch: `fix/ls-wave2b-ultimate` (`e0678b76`).
Status: fixes authored and offline unit tests added in `engine/sem/val1_jetty_protobuf_tests.blood`; Blood code is **uncompiled and unrun** in this pure-authoring pass.

---

## 1. `jetty`: `GzipDecoderSource.java:52`

Diagnostic:
```
org/eclipse/jetty/compression/gzip/internal/GzipDecoderSource.java:52: incompatible types: Object cannot be converted to Inflater
```

### Failing Source Pattern

In `jetty`:
- `CompressionPool<T>` (`org.eclipse.jetty.util.compression.CompressionPool`) declares a non-static inner class `public class Entry implements Closeable` with `public T get()` and `public Entry acquire()`.
- `InflaterPool` (`org.eclipse.jetty.util.compression.InflaterPool`) is a non-generic subclass: `public class InflaterPool extends CompressionPool<Inflater>`.
- `GzipDecoderSource` declares:
  ```java
  private final InflaterPool.Entry inflaterEntry;
  private final Inflater inflater;

  public GzipDecoderSource(Content.Source source, GzipCompression compression, GzipDecoderConfig config) {
      super(source);
      this.compression = compression;
      this.inflaterEntry = compression.getInflaterPool().acquire();
      this.inflater = inflaterEntry.get(); // line 52
  ```

### Minimal Reproducer

```java
class Inflater {}
class CompressionPool<T> {
    public class Entry {
        public T get() { return null; }
    }
    public Entry acquire() { return null; }
}
class InflaterPool extends CompressionPool<Inflater> {}
class Use {
    private final InflaterPool.Entry entry;
    private final Inflater inflater;
    Use(InflaterPool pool) {
        this.entry = pool.acquire();
        this.inflater = entry.get(); // expected Inflater, got Object
    }
}
```

### Root Cause

1. When resolving the field type `InflaterPool.Entry`, `Q.java_type_at` (`engine/sem/java.blood:5678`) calls `q.member(prev_ty, Entry, cx.file).ty`, where `prev_ty` is `TY_TYPE { r: InflaterPool, args: [] }`.
2. `Q.java_found` (`engine/sem/java.blood:1643`) computes the inherited enclosing type arguments `[Inflater]` from `InflaterPool extends CompressionPool<Inflater>`, but `Q.java_sym_ty` (`engine/sem/java.blood:2264`) discards `args` for type symbols (`if is_type_kind(y.kind) { return Ty { k: TY_TYPE, r } }`).
3. `Q.java_type_at` (`engine/sem/java.blood:5685-5689`) attempted to re-attach enclosing type arguments, but gated on `prev_ty.args.len() > 0` and appended `prev_ty.args` directly:
   - Because `InflaterPool` is non-generic, `prev_ty.args.len() == 0`, so `[Inflater]` was dropped and `InflaterPool.Entry` became unparameterized `TY_INST { r: CompressionPool.Entry, args: [] }`.
   - Even when `prev_ty` was generic, copying `prev_ty.args` directly was inaccurate when `prev_ty` transformed type arguments in its `extends` clause (e.g. `class Sub<U> extends Outer<Box<U>> {}`).
4. On line 52, `inflaterEntry.get()` called `Q.java_result` (`engine/sem/java.blood:2781-2788`) with `enc = CompressionPool` and `f.args = []` from outside `CompressionPool`, hitting line 2787 (`return q.java_erased(g)`) and returning `Object` instead of `Inflater`.

### Fix

In `Q.java_type_at` (`engine/sem/java.blood`):
- Remove the `prev_ty.args.len() > 0` gate.
- Compute `enc = q.java_outer_towner(ty.r)`.
- Obtain enclosing type arguments via `q.java_as(prev_ty, enc)` (which preserves raw types per JLS 4.8 because `java_as` returns empty `args` for raw subtypes, and resolves inherited/remapped type arguments transitively).
- If `java_as` yields `.None`, fall back to `prev_ty`'s trailing outer args when `q.java_outer_towner(prev_ty.r) == enc` (handling chained inner types such as `DeepSub.Middle.Leaf`).
- Append those outer args only when `ot_args.len() > 0 && ty.args.len() <= own_n`.

### Related Latent Note (not modified)

- `engine/sem/java.blood:5277` (`outer.new Inner()`) has a similar `ty.args.len() > 0` guard before calling `q.java_as(ty, enc)`. It is not on the `GzipDecoderSource.java:52` path and was left untouched to keep this fix minimal.

---

## 2. `protobuf`: `GeneratedMessage.java:1659`

Diagnostic:
```
GeneratedMessage.java:1659: incompatible types: FieldSet<FieldDescriptorLite<?>> cannot be converted to FieldSet<FieldDescriptor>
```

### Failing Source Pattern

In `protobuf`:
- `FieldSet` (`com.google.protobuf.FieldSet`):
  ```java
  final class FieldSet<T extends FieldSet.FieldDescriptorLite<T>> {
      public interface FieldDescriptorLite<T extends FieldDescriptorLite<T>> extends Comparable<T> {}
      public static <T extends FieldSet.FieldDescriptorLite<T>> FieldSet<T> emptySet() {
          return (FieldSet<T>) DEFAULT_INSTANCE;
      }
  }
  ```
- `Descriptors.FieldDescriptor` implements `FieldSet.FieldDescriptorLite<FieldDescriptor>`.
- `GeneratedMessage.java:1657-1661`:
  ```java
  private FieldSet<FieldDescriptor> buildExtensions() {
      return extensions == null
          ? (FieldSet<FieldDescriptor>) FieldSet.emptySet()
          : extensions.buildPartial();
  }
  ```

### Minimal Reproducer

```java
interface DescriptorLite<T extends DescriptorLite<T>> {}
final class Descriptor implements DescriptorLite<Descriptor> {}
final class FieldSet<T extends DescriptorLite<T>> {
    public static <T extends DescriptorLite<T>> FieldSet<T> emptySet() { return null; }
}
class Use {
    private FieldSet<Descriptor> directCast() {
        return (FieldSet<Descriptor>) FieldSet.emptySet();
    }
}
```

### Root Cause

1. Under JLS 15.16 and 18.5.2, a cast expression does not supply a target type for a generic method invocation inside it. In `Q.java_want` (`engine/sem/java.blood:3681`), `is_cast` is `true` and `t` remains unknown (`!t.known()`).
2. `Q.java_want` (`engine/sem/java.blood:3728`) enters the unconstrained-type-parameter fallback loop for `j = 0` (`T extends FieldDescriptorLite<T>`).
3. Line 3764 calls `q.java_fill_bound(f.r, 0, FieldDescriptorLite<T>, [], Object)` (`engine/sem/java.blood:2719-2737`), which replaces the self-referential `T` inside `FieldDescriptorLite<T>` with `?` (`Object` with `w = W_EXTENDS, ptr = 1`), yielding the concrete non-wildcard type `FieldDescriptorLite<?>`.
   - Note: `FieldDescriptorLite<?>` is not even a valid instantiation of `T extends FieldDescriptorLite<T>`, whereas under JLS 18.4 an inference variable with only a recursive upper bound `α <: F<α>` resolves to a fresh type variable `Z` with bound `F<Z>`.
4. `Q.java_result` (`engine/sem/java.blood:2793`) substitutes `T -> FieldDescriptorLite<?>` into `FieldSet<T>`, producing `FieldSet<FieldDescriptorLite<?>>`.
5. `java_check.blood:1790` checks `q.java_casts(FieldSet<FieldDescriptor>, FieldSet<FieldDescriptorLite<?>>)`. `Q.java_casts` (`engine/sem/java_ex.blood:903`) calls `Q.java_apart(FieldDescriptorLite<?>, FieldDescriptor)` (`engine/sem/java_ex.blood:948-955`). Because neither argument is a wildcard or `TY_VAR` and `java_same` returns `MISFIT`, `java_casts` rejects the cast with `incompatible types: FieldSet<FieldDescriptorLite<?>> cannot be converted to FieldSet<FieldDescriptor>`.

### Fix

In `Q.java_want` (`engine/sem/java.blood:3764`), before calling `q.java_fill_bound`:
- When `is_cast && java_mentions(b0, f.r, j)`, bind `binds[j] = self_args[j].clone()` instead of collapsing the self-reference to `?` via `java_fill_bound`.
- This preserves `T` as a type variable (`TY_VAR`) with its declared F-bound (matching the existing dot-chain pattern at `engine/sem/java.blood:3484-3486` and JLS 18.4 fresh-type-variable resolution), so `Q.java_apart(T, FieldDescriptor)` returns `false` and the unchecked cast `(FieldSet<Descriptor>) FieldSet.emptySet()` is accepted per JLS 5.5.1.
- Non-cast sibling-bound resolution (e.g. `java_hc_tests.blood` `hc_builder_unconstrained_bound`) and non-self-referential cross-parameter bounds (`<E, C extends List<E>>`) continue to use `java_fill_bound` unchanged.

### Verification Notes

- `java_bounds_tell` / `java_unify(FieldDescriptorLite<T>, T, ...)` returns immediately at `engine/sem/java.blood:2887` (`p.k != TY_INST || x.k != TY_INST`) and does not overwrite `binds[0]`.
- `receiver_start` (`engine/sem/ask.blood:105`) stops at `)` before `FieldSet.emptySet()`, so `is_cast` is `true` in both direct casts and ternary arms.
- Offline unit tests in `engine/sem/val1_jetty_protobuf_tests.blood` cover both minimal reproducers, mapped/nested/raw subtypes, and a negative test for invalid concrete-type-arg casts.
- Blood compiler/tests were **not** executed in this pure-authoring task.
