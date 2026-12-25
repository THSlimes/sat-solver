from model.bool_formula import Var
from solving.solver import NaiveSolver, SmartSolver
from util import dict_union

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

    solver = NaiveSolver()
    solver = SmartSolver()

    # f = a >> b
    f = (a | b) & (b | c)
    # f = a.eq(b)
    # f = ((a & b & True) >> c).eq(d) | e | False
    # f = ((a & b) >> (c | ~d)).eq((e & f & ~g) | (h >> (i | j)))
    # f = (a | b) & (b | c) & (d | e)
    print(f)

    f = f.simplify_fully()
    print(f)

    f = f.to_cnf()
    print(f)

    for ass in solver.solutions(f):
        print(ass)
