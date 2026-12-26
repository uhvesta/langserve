// The two halves.
package p

type Reader interface {
	Read() []byte
}

type Writer interface {
	Write([]byte)
}
