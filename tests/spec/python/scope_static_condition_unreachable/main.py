# directives: version and platform checks make the other branch unchecked
import sys
from typing import TYPE_CHECKING

if sys.version_info < (3, 0):
    bad: int = "never checked"

if not TYPE_CHECKING:
    also_bad: int = "never checked"
else:
    checked: int = "checked"  # ERROR str assigned to int
