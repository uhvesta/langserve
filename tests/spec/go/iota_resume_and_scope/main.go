// Iota: counts specs even when unused; only defined inside constant declarations.
package p

type Weekday int

const (
	Sun Weekday = iota
	Mon
	Tue
	skip = 100
	more
	Fri = Weekday(iota)
)

var a [Fri]int = [5]int{}
var b [more]int = [100]int{}

const single = iota
const other = iota

var c [single + other]int = [0]int{}
var d = iota // ERROR iota outside constant declaration

func use() {
	const (
		p = 1 << iota
		q
		r
	)
	var x [p + q + r]int
	_ = x
	//  ^ type: [7]int
	m := Mon
	//   ^ def: 8
	_ = m
	//  ^ type: Weekday
	n := skip
	_ = n
	//  ^ type: int
}
