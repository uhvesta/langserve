// For statements with range clause: the exact shape an iterator function needs.
package p

type MyBool bool

func a(func(int))             {}
func b(func(int) int)         {}
func c(func(int) bool) bool   { return true }
func d(func(int, int, int) bool) {}
func e(int)                   {}
func f(func(...int) bool)     {}
func g(func(int) MyBool)      {}
func h(func(int) bool, int)   {}

type Y func(int) bool

func i(Y) {}

func use() {
	for range a { // ERROR yield returns nothing
	}
	for range b { // ERROR yield returns int
	}
	for range c { // ERROR iterator returns a value
	}
	for range d { // ERROR yield takes three
	}
	for range e { // ERROR parameter is not a func
	}
	for range f { // ERROR variadic yield
	}
	for range g { // ERROR yield returns a named boolean
	}
	for range h { // ERROR two parameters
	}
	for range i {
	}
}
