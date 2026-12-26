// An embedded type with an unexported field of the same name.
package lib

type T struct{ val int }

func (T) Run() {}
