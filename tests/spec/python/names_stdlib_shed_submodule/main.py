# stdlib submodules present in bundled typeshed (e.g. Python 3.14 string.templatelib) do not report unresolved-import
from string.templatelib import Template

def show_t(t: Template) -> Template:
    return t
