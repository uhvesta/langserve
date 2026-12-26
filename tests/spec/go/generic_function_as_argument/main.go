// A generic function given as an argument: its type parameters are inferred with those of the call.
package p

type Whole interface{ ~int | ~int64 }
type Real interface{ ~float32 | ~float64 }

func Partial[A, B, R any](f func(a A, b B) R, a A) func(B) R { return nil }
func Has[K comparable, V any](m map[K]V, k K) bool           { return false }
func Map[T, R any](in []T, f func(T) R) []R                  { return nil }
func Ptr[T any](v T) *T                                      { return &v }
func Mean[T Real | Whole](in []T) T                          { return in[0] }

func use[T comparable](set map[T]struct{}, in []T) {
	has := Partial(Has, set)
	_ = has
	//  ^ type: func(T) bool
	ptrs := Map(in, Ptr)
	_ = ptrs
	//  ^ type: []*T
	_ = Map(in, Ptr)
	//  ^ type: func(in []T, f func(T) *T) []*T
	_ = Map(in, Ptr)
	//          ^ type: func(v T) *T
}

func Total[T Real | Whole](in ...T) T { return Mean(in) }
//   ^ type: func[T Real | Whole](in ...T) T

type Box[F any] struct{ f F }

func (b Box[F]) As[P *F](p P) P { return p }

type Visit func(int)

func seen[T any](T) {}

func given[F func(int)](b Box[bool]) {
	v := []Visit{seen}
	_ = v
	//  ^ type: []Visit
	_ = map[int]F{1: seen}
	//               ^ type: func(int)
	p := b.As(new(bool))
	_ = p
	//  ^ type: *bool
}
