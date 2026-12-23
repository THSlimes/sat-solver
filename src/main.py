from model.bool_formula import F, Var

if __name__ == "__main__":
    a = Var("a")
    b = Var("b")
    c = Var("c")
    d = Var("d")
    e = Var("e")

    f = ((a & b & True) >> c).eq(d) | e | False
    print(f)

    f = f.to_cnf()
    print(f)
