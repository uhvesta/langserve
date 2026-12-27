// Promoted methods, method values/expressions, generic interfaces, embedded
// pointer receivers, and generic type alias method resolution.
package p

type Base struct{}

func (Base) Greet() string { return "hi" }

type Sub struct{ Base }
type Greeter interface{ Greet() string }

func callFn(f func() string) string { return f() }

func UsePromotedAndMethodVals(s Sub, b Base) {
	g := s.Greet()
	//     ^ def: 7
	//     ^ type: func() string
	mv := b.Greet
	//      ^ def: 7
	//      ^ type: func() string
	me := Base.Greet
	//         ^ def: 7
	mp := (*Base).Greet
	//            ^ def: 7
	var _ Greeter = s
	_, _, _, _ = g, mv(), me(b), mp(&b)
	_ = callFn(s.Greet)
	//           ^ def: 7
}

type Repo[T any] interface{ Fetch(id string) (T, error) }
type MemRepo[T any] struct{}

func (MemRepo[T]) Fetch(id string) (T, error) {
	_ = id
	var z T
	return z, nil
}

type RepoAlias[T any] = MemRepo[T]

func UseGenericRepo(r Repo[string], m RepoAlias[int]) {
	s, _ := r.Fetch("1")
	//        ^ def: 31
	n, _ := m.Fetch("2")
	//        ^ def: 34
	_, _ = s, n
	//     ^ type: string
}

type Res struct{}

func (*Res) Close() error { return nil }

type WrapRes struct{ *Res }

func UseWrapRes(w WrapRes) error {
	return w.Close()
	//       ^ def: 53
}
