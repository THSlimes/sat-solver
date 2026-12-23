from model.bool_formula import Var

if __name__ == "__main__":
    f = ((Var("a") & Var("b")) >> Var("c")).eq(Var("d")) | Var("e")

    print(f)
    print(repr(f))
