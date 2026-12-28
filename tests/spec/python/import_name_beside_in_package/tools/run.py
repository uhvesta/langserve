"""A script sees what lies beside it."""
import helper
from helper import two  # ERROR!
from helper.inner import three  # ERROR!

print(helper.one(), two, three)
helper.four()  # ERROR!
