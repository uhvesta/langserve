// Embedded interfaces: a method leads to the interface that declares it, across files.
package p

type RW interface {
	Reader
	Writer
}

func use(rw RW) {
	n := rw.Read()
	//      ^ def: io.go:5
	_ = n
	//  ^ type: []byte
	rw.Write(n)
	// ^ def: io.go:9
}
