// What the tests of a package declare, only they see: methods, names and what follows from them.
package a

type T struct{}

type Shape interface{ Area() int }

func is(v any) bool { _, ok := v.(Shape); return ok }
