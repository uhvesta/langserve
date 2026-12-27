# os.name == "nt" branch is dead on Linux; references resolve to the else branch
import os

if os.name == "nt":
    sep_prefix = "win"
else:
    sep_prefix = ""

print(sep_prefix)
     #^ def: 7
