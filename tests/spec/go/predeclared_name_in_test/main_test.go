package p

func new[T any](v T) *T { return &v }

func max(a, b float64) string { return "" }

func check() {
	n := new("a")
	//   ^ def: 3
	_ = n
	//  ^ type: *string
	m := max(1, 2)
	//   ^ def: 5
	_ = m
	//  ^ type: string
}
