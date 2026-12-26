// Method sets: a generic method does not implement an interface method.
package p

type I interface{ Do(int) int }

type T struct{}

func (T) Do[X any](x X) X { return x }

var _ I = T{} // ERROR generic method cannot implement

type J interface {
	M[T any](T) // ERROR interface method cannot have type parameters
}
