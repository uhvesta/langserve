// Methods declared through an alias belong to the type it stands for.
package p

type T struct{ field int }
type A = T

func (T) m()     {}
func (*T) n()    {}
func (A) m()     {} // ERROR method T.m already declared
func (*A) field() {} // ERROR field and method with the same name field

func use(t T) { t.n() }
