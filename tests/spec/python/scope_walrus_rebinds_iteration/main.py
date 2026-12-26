# expressions 6.12: an assignment expression cannot rebind a comprehension iteration variable
items = [j := 0 for j in range(3)]  # ERROR! cannot rebind iteration variable
