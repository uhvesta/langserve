# distributing.rst import resolution: a .pyi stub takes precedence over the .py
import mod

mod.declared().upper()
mod.declared().bit_length()  # ERROR stub says str
mod.hidden()  # ERROR not declared in stub
