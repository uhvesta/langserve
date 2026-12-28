from old.identity import Credential
from older.identity import Credential as Other
from old.core.missing import X  # ERROR!
from older.core.missing import Y  # ERROR!
from own.missing import Z  # ERROR!
from own.data.missing import W  # ERROR!

print(Credential, Other, X, Y, Z, W)
