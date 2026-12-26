// Method values: taken through pointers and embedding, the receiver is bound.
package p

type T struct{ n int }

func (T) Get() int { return 0 }
func (*T) Set(int) {}

type W struct{ *T }
type V struct{ T }

func use(w W, v V, pv *V) {
	a := w.Get
	_ = a
	//  ^ type: func() int
	b := v.Set
	_ = b
	//  ^ type: func(int)
	c := pv.Get
	_ = c
	//  ^ type: func() int
	d := (*V).Set
	_ = d
	//  ^ type: func(*V, int)
	e := W.Set
	_ = e
	//  ^ type: func(W, int)
	_ = V.Set // ERROR Set needs pointer
}
