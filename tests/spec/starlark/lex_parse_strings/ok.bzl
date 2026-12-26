# String literals: octal, hex, unicode, raw and continuation forms.
def check():
    a = "\101-\132\x41\u0041\t\n\\"
    b = r"a\qb\
c"
    c = """multi
"line" ''
"""
    d = 'ab\
cd'
    if d != "abcd":
        fail(a, b, c)
