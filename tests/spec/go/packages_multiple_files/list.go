// Second file of the package.
package p

const size = 8

var count Count = 2

type Count int

type List struct {
	head *elem
}

type elem struct{ next *elem }

func (l *List) Len() (n int) {
	for e := l.head; e != nil; e = e.next {
	//                               ^ def: 14
		n++
	}
	return
}
