from old.identity import Credential
from older.identity import Credential as Other
from old.core.certificate import X
from older.core.certificate import Y
from own.missing import Z  # ERROR!
from own.data.missing import W  # ERROR!

print(Credential, Other, X, Y, Z, W)
