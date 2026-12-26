// Type inference: methods of the argument type determine a method constraint's type argument.
package p

type Getter[T any] interface{ Get() T }

type Box struct{}

func (Box) Get() string { return "" }

type PBox struct{}

func (*PBox) Get() int { return 0 }

func Fetch[G Getter[T], T any](g G) T       { return g.Get() }
func Fetch2[T any](g Getter[T]) T           { return g.Get() }
func Both[T any](a, b Getter[T]) (x, y T) { return }

func use() {
	a := Fetch(Box{})
	_ = a
	//  ^ type: string
	b := Fetch2(&PBox{})
	_ = b
	//  ^ type: int
	_ = Fetch(PBox{}) // ERROR PBox lacks Get
	_, _ = Both(Box{}, &PBox{}) // ERROR string and int conflict
}
