# import.rst 5.3: modules that import each other, used through module attributes
import alpha
import beta

alpha.make().peer().name.upper()
beta.make().peer().name.upper()  # ERROR int has no upper
