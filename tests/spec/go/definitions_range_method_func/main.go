package p

type Entry struct {
	startTime int
}

type Map[K comparable, V any] struct{}

func (m *Map[K, V]) Range(f func(key K, value V) bool) {}

type Box struct{}

func (b *Box) All(yield func(Entry) bool) {}

func All(yield func(Entry) bool) {}

func use(m *Map[int, Entry], b *Box) {
	for _, e := range m.Range {
		_ = e.startTime
		//    ^ def: 4
		_ = e.startTime
		//    ^ type: int
	}
	for e := range b.All {
		_ = e.startTime
		//    ^ def: 4
		_ = e.startTime
		//    ^ type: int
	}
	for e := range All {
		_ = e.startTime
		//    ^ def: 4
		_ = e.startTime
		//    ^ type: int
	}
}
