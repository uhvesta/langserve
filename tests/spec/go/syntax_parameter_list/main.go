// An error in a parameter list leaves the rest of the file in step.
package p

type T struct {
	f func(int, string)
}

func use() {
	ts := []T{
		{
			func(t &&int, s string) { // ERROR unexpected && in parameter list
				_ = s
			},
		},
	}
	for range ts {
	}
}
