package lib

type key struct{ from, to string }

func (k key) flip() key { return key{k.to, k.from} }
