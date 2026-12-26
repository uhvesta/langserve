// A library with an unexported type that leaks through exported results.
package lib

const limit = 1

type inner struct{ Public int }

type T struct {
	Name   string
	secret int
}

func New() *T               { return &T{} }
func (*T) hidden()          {}
func (*T) Visible()         {}
func (*T) Get() (i inner)   { return }
