// General interfaces: unions, tilde terms and methods intersect.
package p

type MyInt int

func (MyInt) String() string { return "" }

type Stringish interface {
	~int | ~string
	String() string
}

type OnlyInt interface {
	~int | ~string
	int | MyInt
}

func S[T Stringish](v T) string { return v.String() }
func O[T OnlyInt](v T) T        { return v + 1 }

func use() {
	_ = S(MyInt(1))
	_ = S(1) // ERROR int lacks String
	_ = O(1)
	_ = O(MyInt(1))
	_ = O("s") // ERROR string is not in the type set
}

var x OnlyInt // ERROR constraint interface used as type

type F struct {
	s Stringish // ERROR constraint interface used as type
}
