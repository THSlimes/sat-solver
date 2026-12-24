from model.bool_formula import Var
from solving.solver import NaiveSolver, SmartSolver

if __name__ == "__main__":
    a = Var("a")
    b = Var("b")
    c = Var("c")
    d = Var("d")
    e = Var("e")
    f = Var("f")
    g = Var("g")
    h = Var("h")
    i = Var("i")
    j = Var("j")

    solver = SmartSolver()

    # f = a >> b
    # f = a.eq(b)
    # f = ((a & b & True) >> c).eq(d) | e | False
    # f = ((a & b) >> (c | ~d)).eq((e & f & ~g) | (h >> (i | j)))
    f = (a | b) & (b | c) & (d | e)
    print(f)

    f = f.simplify_fully()
    print(f)

    f = f.to_cnf()
    print(f)

    ass = solver.solve(f)
    if ass is None:
        print("unsatisfiable")
    else:
        print("satisfiable", ass)
