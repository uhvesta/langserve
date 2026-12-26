// Declarations and scope: a local's scope begins after its declaration, a local type's at its name.
package p

var x = "global"

func a() {
	x := len(x)
	//       ^ def: 4
	_ = x + 1
	//  ^ type: int
}

func b() {
	var x []int = []int{len(x)}
	_ = x
}

type T int

func c() {
	type T []T
	var v T = T{T{}}
	_ = v
}

func d() {
	const x = len(x) + 1 // ERROR outer x is a variable
	_ = x
}

func e() {
	f := func() int { return f() } // ERROR undefined f
	_ = f
	var g func()
	g = func() { g() }
}

func h() {
	int := int(3)
	var y int // ERROR int is not a type
	_ = int
}
