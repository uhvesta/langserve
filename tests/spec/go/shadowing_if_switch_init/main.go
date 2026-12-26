// If and switch statements: init variables live through every branch and are gone after.
package p

func get() (int, bool) { return 0, true }

func a() {
	if v, ok := get(); ok {
		_ = v
	} else if w := v + 1; w > 0 {
		var z = v
		//      ^ def: 7
		_ = z
	} else {
		_, _ = v, w
		//        ^ def: 9
	}
	_ = v // ERROR undefined v
}

func b() {
	switch v, _ := get(); {
	case v > 0:
		v := "inner"
		_ = v
		//  ^ type: string
	default:
		_ = v
		//  ^ type: int
	}
	for i := 0; i < 1; i++ {
		i := "s"
		_ = i
		//  ^ type: string
	}
	_ = i // ERROR undefined i
}
