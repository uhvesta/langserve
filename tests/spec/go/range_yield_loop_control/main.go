// Range over functions: break, continue, return, defer and labels work inside the body.
package p

func seq(yield func(int) bool) {}

func find() (int, bool) {
outer:
	for x := range seq {
		for y := range seq {
			if y > x {
				continue outer
			}
			if y == 0 {
				break outer
			}
		}
		defer func() {}()
		return x, true
	}
	return 0, false
}

func bad() int {
	for range seq {
		return 1
	}
} // ERROR missing return

func scope() {
	for x := range seq { // ERROR outer x declared and not used
		x := "s"
		_ = x
		//  ^ type: string
	}
	var fs []func() int
	for x := range seq {
		fs = append(fs, func() int { return x })
	}
	_ = x // ERROR undefined x
}
