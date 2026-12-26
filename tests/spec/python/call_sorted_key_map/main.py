# generics: a lambda argument is typed from the other argument of the call
words = ["b", "a"]
sorted(words, key=lambda w: w.upper())[0].upper()
list(map(lambda w: len(w), words))[0].bit_length()
max(words, key=lambda w: w.bit_length())  # ERROR str has no bit_length
