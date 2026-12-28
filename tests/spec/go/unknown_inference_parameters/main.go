// A parameter whose type is not known may be what decides the type arguments.
package p

import "time"

type Seq = Gone // ERROR undefined: Gone

func collect[T any](s Seq) []T                    { return nil }
func pair[K comparable, V any](m Seq, k K) V      { var v V; return v }
func each[T any](n int, s ...Seq) T               { var v T; return v }
func limit[T ~int64](v, def, max T) T             { return v }
func visit[T any](c interface{ All() Seq }) (t T) { return }
func apply[T any](f func(T) Seq, v T) T           { return v }
func none[T any](n int) (t T)                     { return }

func ident[T any](v T) Seq { return nil }

var gone Seq

func use() {
	_ = collect(gone)
	_ = pair(gone, 1)
	_ = each(1, gone)
	_ = limit(gone, 0, 5)
	_ = limit(time.Second, 0, 5)
	_ = visit(gone)
	_ = apply(ident, 1)
	_ = none(1)        // ERROR cannot infer T
	_ = limit(0, 1, 5) // ERROR int does not satisfy ~int64
}
