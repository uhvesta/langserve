# expressions 6.2.9 yield: not allowed outside a function body
class A:
    x = yield  # ERROR! yield outside function
