// Method sets: a type parameter has its constraint's methods, not a method from a term.
package p

type T struct{ a int }

func (T) M() {}

type HasM interface {
	T
	M()
}

func A[P T](p P) {
	p.M() // ERROR type term alone contributes no method
}

func B[P HasM](p P) { p.M() }

type S interface {
	~string
	Len() int
}

func C[P S](p P) int { return p.Len() + len(p) }

func D[P interface{ M() }](p *P) {
	p.M() // ERROR pointer to type parameter has no methods
	(*p).M()
}

func E[P any](p P) {
	p.M() // ERROR any has no method M
}

type PM[E any] interface {
	*E
	Set(string)
}

type Cfg struct{}

func (*Cfg) Set(string) {}

func F[E any, P PM[E]]() E {
	var v E
	P(&v).Set("x")
	return v
}

func use() {
	c := F[Cfg]()
	_ = c
	//  ^ type: Cfg
	_ = F[int] // ERROR *int has no Set
}
