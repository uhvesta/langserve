// Declarations: two local types with one name in different scopes are different types.
package p

type T struct{ a int }

func one() any {
	type T struct{ a int }
	return T{1}
}

func use() {
	var g T
	{
		type T struct{ a int }
		var l T
		g = l // ERROR inner T is not outer T
		l = struct{ a int }{}
		_ = l
	}
	type U = T
	var u U = g
	var v T = one() // ERROR any needs assertion
	w := one().(T)
	_, _, _ = u, v, w
}
