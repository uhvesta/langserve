# Name binding: += on a global.
X = []
X += [1]  # ERROR augmented assignment rebinds
