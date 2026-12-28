// A constant declared with a type that is not known does not have the type of its value.
package p

const mode Gone = 0777 // ERROR undefined: Gone

const (
	first Gone = iota // ERROR undefined: Gone
	second
)

func use() (string, error) {
	if mode.Perm() != second.Perm() {
		return mode, second
	}
	var e error = first
	var s string = mode
	_ = e
	return s, nil
}

const known uint8 = 7

var wrong string = known // ERROR uint8 is not string
