// Declarations and scope: which declaration each use of a repeated name denotes.
package p

var v = 1

type v2 struct{ v int }

func f(v string) {
	_ = v
	//  ^ def: 8
	for v := range 3 {
		_ = v
		//  ^ def: 11
	}
	{
		var v v2
		_ = v.v
		//    ^ def: 6
	}
	func(v bool) {
		_ = v
		//  ^ def: 20
	}(true)
}

func g() (r int) {
	_ = v
	//  ^ def: 4
	_ = r
	//  ^ def: 26
	var s v2
	_ = s
	//  ^ def: 31
	var t = v2{v: v}
	//            ^ def: 4
	_ = t
	return
}
