"""
eigen with rigidDiaphragm + constraints Lagrange + system SuperLU

Three stories, 4 columns, rigid diaphragm per floor (master node at the center carrying the mass), eigen(4).
With system UmfPack, xara 0.0.47 raised a proper XaraError instead.
Expected: eigenvalues or a Python exception. OpenSeesPy 3.8 with the same model and system returns the correct
eigenvalues (31.68, 31.68, 208.4, 1358). xara: the process dies with 0xC0000005 (exit code 3221225477).
"""
import pytest


def construir(model, pisos=3):
    cols = [(1, 0.0, 0.0), (2, 6.0, 0.0), (3, 0.0, 6.0), (4, 6.0, 6.0)]
    model.geomTransf("Linear", 1, 1.0, 0.0, 0.0)
    for k, x, y in cols:
        model.node(k, x, y, 0.0)
        model.fix(k, 1, 1, 1, 1, 1, 1)
    t = 1
    for p in range(1, pisos + 1):
        for k, x, y in cols:
            model.node(100 * p + k, x, y, 3.0 * p)
            model.element("elasticBeamColumn", t, 
                          k if p == 1 else 100 * (p - 1) + k, 100 * p + k,
                          0.25, 2.5e7, 1e7, 0.009, 0.005, 0.005, 1)
            t += 1
        model.node(100 * p + 99, 3.0, 3.0, 3.0 * p)
        model.fix(100 * p + 99, 0, 0, 1, 1, 1, 0)
        model.mass(100 * p + 99, 50.0, 50.0, 0.0, 0.0, 0.0, 300.0)
        model.rigidDiaphragm(3, 100 * p + 99, *(100 * p + k for k, _, _ in cols))

    model.constraints("Lagrange")
    model.numberer("RCM")
    model.system("SuperLU")
    return model.eigen(4)


def test():
    reference = [31.683783848680726, 31.68378384868077, 208.37633761901935, 1358.4380434637176]
    import xara
    ops = xara.Model(ndm=3, ndf=6)
    try:
        ev = construir(ops)
        print(f"xara: eigenvalues = {ev}")
    except Exception as exc:
        print(f"xara: Python exception {type(exc).__name__}: {str(exc)[:200]}")

    assert True
    assert ev == pytest.approx(reference, 1e-12)

if __name__ == "__main__":
    test()
