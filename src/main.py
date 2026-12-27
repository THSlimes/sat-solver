from src.model.bool_formula import Var, as_true_set
from src.solving.smarter_solver import SmarterSolver
from src.solving.smart_solver import SmartSolver
from src.solving.naive_solver import NaiveSolver
from src.util import dict_union, include_exclude_subsets
from test.solving.formula_generation import gen_rand_formula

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

    # solver = NaiveSolver()
    # solver = SmartSolver()
    solver = SmarterSolver()

    # f = a >> b
    # f = (a | b) & (b | c)
    # f = a.eq(b)
    # f = ((a & b & True) >> c).eq(d) | e | False
    # f = ((a & b) >> (c | ~d)).eq((e & f & ~g) | (h >> (i | j)))
    # f = (a | b) & (b | c) & (d | e)
    # print(f)

    # for ass in solver.solutions(f):
    #     print(as_true_set(ass))

    for _ in range(0, 10):
        print()
        form = gen_rand_formula(5, [a, b, c, d, e, f, g, h, i, j])
        print(form)
        form_simpl = form.simplify_fully()
        print(form_simpl)

        for ass in solver.solutions(form):
            print(ass)
