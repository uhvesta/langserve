// Label scopes: labels do not clash with other names and each function has its own.
package p

func a(n int) {
n:
	for n > 0 {
		n--
		if n == 1 {
			break n
			//    ^ def: 5
		}
		continue n
	}
	goto n
	//   ^ def: 5
}

func b() {
	x := 0
x:
	x++
	if x < 3 {
		goto x
		//   ^ def: 20
	}
}
