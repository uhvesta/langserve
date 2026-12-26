// The type of a name in the words of the language: aliases, instances, lengths, built-ins.
package p

import (
	"fmt"
	"unsafe"
)

const width = 1 << 2

type Pair[K comparable, V any] struct {
	Key K
	Val V
}

type Text = string

func (p Pair[A, B]) Swap(f func(A) B) (key B, ok bool) { return f(p.Key), true }

func Map[T, U any](in []T, f func(T) U) []U { return nil }

func use(b []byte, r rune, s fmt.Stringer, t Text, more ...int) {
	_ = b
	//  ^ type: []byte
	_ = r
	//  ^ type: rune
	_ = s
	//  ^ type: fmt.Stringer
	_ = t
	//  ^ type: Text
	_ = more
	//  ^ type: []int
	grid := [...][width]int{{1}, {2}, 4: {3}}
	_ = grid
	//  ^ type: [5][4]int
	raw := [unsafe.Sizeof(grid)]byte{}
	_ = raw
	//  ^ type: [160]byte
	p := Pair[Text, map[string][]error]{}
	_ = p
	//  ^ type: Pair[Text, map[string][]error]
	swap := p.Swap
	_ = swap
	//  ^ type: func(f func(Text) map[string][]error) (key map[string][]error, ok bool)
	_ = Map(b, func(x byte) *Text { return nil })
	//  ^ type: func(in []byte, f func(byte) *Text) []*Text
	b = append(b, "text"...)
	//  ^ type: func([]byte, string...) []byte
	var c <-chan struct{ A, B int }
	_ = c
	//  ^ type: <-chan struct{A int; B int}
	d := uint8(3) << 1
	_ = d
	//  ^ type: uint8
	e := 'a' + 1.0
	_ = e
	//  ^ type: float64
	g := (*Pair[int, int]).Swap
	_ = g
	//  ^ type: func(p *Pair[int, int], f func(int) int) (key int, ok bool)
}

var none = [...]string{}

func count() {
	const most = 1e3
	for i := range int(most) {
		//             ^ type: int
		_ = i
		//  ^ type: int
	}
	_ = int(most)
	//      ^ type: int
	_ = make([]int, most)
	//              ^ type: int
	_ = none
	//  ^ type: [0]string
}

type Small interface{ ~int8 | ~int16 }
type Whole interface{ Small | Small | ~int16 } // interfaces in a union may overlap

func least[T Whole | string](x T) {}
//   ^ type: func[T Whole | string](x T)
