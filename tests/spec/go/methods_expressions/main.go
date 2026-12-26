// Method expressions and method values: the signature takes the receiver as written.
package p

type T struct{}

func (T) V(a int) string  { return "" }
func (*T) P(b float64)    {}

type I interface{ M(int) bool }

func use(t T, i I) {
	a := T.V
	_ = a
	//  ^ type: func(_ T, a int) string
	b := (*T).P
	_ = b
	//  ^ type: func(_ *T, b float64)
	c := (*T).V
	_ = c
	//  ^ type: func(_ *T, a int) string
	d := T.P // ERROR pointer method on value type
	e := I.M
	_ = e
	//  ^ type: func(I, int) bool
	f := i.M
	_ = f
	//  ^ type: func(int) bool
	g := t.P
	_ = g
	//  ^ type: func(b float64)
	_ = T.V(t, 1)
	_ = T.V(&t, 1) // ERROR *T is not T
	(*T).P(&t, 1)
	(*T).P(t, 1) // ERROR T is not *T
	_ = d
}
