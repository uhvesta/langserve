// Type inference: arguments, constraint core types, and results feed one another.
package p

type List []int

func First[S ~[]E, E any](s S) (S, E) { return s, s[0] }
func Map[T, U any](s []T, f func(T) U) []U {
	out := []U{}
	for _, v := range s {
		out = append(out, f(v))
	}
	return out
}

func use(l List) {
	a, b := First(l)
	_ = a
	//  ^ type: List
	_ = b
	//  ^ type: int
	c := Map(l, func(i int) string { return "" })
	_ = c
	//  ^ type: []string
	d := Map(Map(c, func(s string) float64 { return 0 }), func(f float64) List { return nil })
	_ = d
	//  ^ type: []List
	_ = Map(l, func(s string) int { return 0 }) // ERROR string does not match int
}
