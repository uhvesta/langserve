// Source file organization: package scope spans files and declarations may come in any order.
package p

var total = count * size

func use(l *List) {
	n := l.Len()
	//     ^ def: list.go:16
	_ = n
	//  ^ type: int
	var t = total
	//      ^ def: 4
	_ = t
	//  ^ type: Count
	var h = l.head
	//        ^ def: list.go:11
	_ = h
	//  ^ type: *elem
}
