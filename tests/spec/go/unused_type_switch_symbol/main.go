// Type switches: the symbol is used if any clause uses it.
package p

func a(x any) {
	switch v := x.(type) { // ERROR v declared and not used
	case int:
	case string:
	}
}

func b(x any) {
	switch v := x.(type) {
	case int:
	case string:
		_ = v
	}
}

func c(x any) {
	switch v := x.(type) { // ERROR v declared and not used
	default:
	}
}
