// Method declarations: a generic method has its own type parameters (Go 1.27).
package p

type Seq[E any] []E

func (s Seq[E]) Map[F any](f func(E) F) Seq[F] {
	r := Seq[F]{}
	for _, v := range s {
		r = append(r, f(v))
	}
	return r
}

type C struct{}

func (C) Id[T any](v T) T { return v }

func use() {
	s := Seq[int]{1}
	a := s.Map(func(int) string { return "" })
	_ = a
	//  ^ type: Seq[string]
	b := a.Map(func(s string) bool { return s == "" }).Map(func(b bool) int { return 0 })
	_ = b
	//  ^ type: Seq[int]
	var c C
	d := c.Id("x")
	_ = d
	//  ^ type: string
	e := c.Id[float32](1)
	_ = e
	//  ^ type: float32
	f := c.Id[int]
	_ = f
	g := c.Id // ERROR cannot infer T
	_ = g
	_ = c.Id[int]("s") // ERROR string is not int
}
