"""A directory without `__init__.py` does not say that nothing else goes by its name: the standard
library has a package `test`, and other distributions may add to `google`."""
import test.support
from test.support import os_helper
from test import support
import google.ours

print(os_helper.TESTFN is not None, support is test.support, google.ours.Y)
