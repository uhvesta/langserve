# simple_stmts 7.9 break: must be in a loop that is not across a function boundary
for i in range(3):
    def f() -> None:
        break  # ERROR! break outside loop
