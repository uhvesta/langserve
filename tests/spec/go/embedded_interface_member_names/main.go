// The name of an embedded interface is not a member of it; a method of the same name is.
package p

type Closer interface{ Closer() string }

type Both interface {
	Closer
	Read() int
}

type File struct{ Closer }

func use(b Both, f File) {
	x := b.Closer()
	//     ^ def: 4
	_ = x
	//  ^ type: string
	c := f.Closer
	//     ^ def: 11
	_ = c
	//  ^ type: Closer
}
