import pytest
import xara


@pytest.mark.parametrize("form", ["D", "V", "A"], ids=["displacement", "velocity", "acceleration"])
def test_newmark_lagrange_constraints(form):
    """All three Newmark unknowns must equilibrate the linear constraints in one correction."""
    dt, gamma, beta = 0.2, 0.5, 0.25  # c1 = 1, 0.1, 0.01 for D, V, A
    stiffness, mass = 100.0, 2.0
    support_rate, load_rate = 0.05, 20.0

    ops = xara.Model(ndm=1, ndf=1)
    ops.node(1, 0.0)
    ops.node(2, 0.0)
    ops.node(3, 0.0)
    ops.mass(2, mass)
    ops.uniaxialMaterial("Elastic", 1, stiffness)
    ops.element("zeroLength", 1, 1, 2, "-mat", 1, "-dir", 1)
    ops.equalDOF(2, 3, 1)

    ops.timeSeries("Linear", 1)
    ops.pattern("Plain", 1, 1)
    ops.sp(1, 1, support_rate, pattern=1)
    ops.load(3, load_rate)

    ops.constraints("Lagrange")
    ops.numberer("Plain")
    ops.system("FullGeneral")
    ops.test("NormUnbalance", 1e-10, 1)
    ops.algorithm("Newton")
    ops.integrator("Newmark", gamma, beta, "-form", form)
    ops.analysis("Transient")
    assert ops.analyze(1, dt) == 0

    # From rest, a = u / (beta * dt**2) and m*a + k*(u - u_support) = load.
    support = support_rate * dt
    load = load_rate * dt
    disp = (load + stiffness * support) / (stiffness + mass / (beta * dt**2))
    assert ops.nodeDisp(1, 1) == pytest.approx(support)
    assert ops.nodeDisp(2, 1) == pytest.approx(disp)
    assert ops.nodeDisp(3, 1) == pytest.approx(disp)
    ops.reactions()
    assert ops.nodeReaction(1, 1) == pytest.approx(stiffness * (support - disp))
