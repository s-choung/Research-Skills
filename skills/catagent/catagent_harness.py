"""CatAgent lite harness: adsorption energies on pure-metal surfaces.

Local companion of the CatAgent web service (https://catagent.schoung.com).
It implements the pure-metal subset of the CatAgent harness API with the same
function names, so a pure-metal script written for the service also runs here:

    build_slab, ontop_sites, surface_symbols, make_adsorbate, add_adsorbate_at,
    gas_energy, reference_energy, relax, adsorption_energy, site_scan,
    reaction_energy, save_structure

Alloy, high-entropy-alloy and rutile-oxide builders, the computational-hydrogen-
electrode ("che") reference scheme, site-resolved scans and activity scores are
available through the CatAgent API only (see SKILL.md, remote mode).

Calculator: MACE-MP-0 small on CPU. To use another ASE calculator, replace the
body of get_calculator().
"""
from __future__ import annotations

import numpy as _np
from ase import Atoms as _Atoms
from ase.io import write as _ase_write

_REMOTE_ONLY = ("{name} is not part of the lite harness; run it through the CatAgent API "
                "(https://catagent.schoung.com, see SKILL.md remote mode)")

_CALC = None


def get_calculator():
    """Shared ASE calculator (MACE-MP-0 small, CPU). Replace the body to plug in
    another MLIP; everything else in this file only needs an ASE calculator."""
    global _CALC
    if _CALC is None:
        from mace.calculators import mace_mp as _mace_mp
        _CALC = _mace_mp(model="small", device="cpu", default_dtype="float32")
        print("[harness] calculator: MACE-MP-0 small (CPU)")
    return _CALC


# experimental lattice constants (Angstrom)
_FCC_A = {"Pt": 3.92, "Pd": 3.89, "Au": 4.08, "Ag": 4.09, "Cu": 3.61, "Ni": 3.52,
          "Rh": 3.80, "Ir": 3.84, "Al": 4.05}
_HCP = {"Ru": (2.71, 4.28), "Os": (2.73, 4.32), "Re": (2.76, 4.46), "Co": (2.51, 4.07),
        "Zn": (2.66, 4.95), "Ti": (2.95, 4.68)}
_BCC = {"Fe": 2.87, "W": 3.16, "Mo": 3.15, "V": 3.03, "Cr": 2.88, "Nb": 3.30, "Ta": 3.31}


def build_slab(element="Pt", facet="111", size=(3, 3, 4), vacuum=10.0, a=None):
    """Clean single-element slab. facet: fcc '111'|'100'|'110'|'211', hcp '0001',
    bcc '110'|'100'. size=(nx, ny, layers), at most 4x4x5. Tags: 1 = top layer."""
    from ase.build import bcc100, bcc110, fcc100, fcc110, fcc111, fcc211, hcp0001
    nx, ny, nz = size
    if nx > 4 or ny > 4 or nz > 5:
        raise ValueError(f"slab size {size} too large: in-plane <= 4x4, layers <= 5")
    facet = str(facet).replace("(", "").replace(")", "")
    if element in _FCC_A:
        fn = {"111": fcc111, "100": fcc100, "110": fcc110, "211": fcc211}.get(facet)
        if fn is None:
            raise ValueError(f"fcc facet {facet} unsupported (111/100/110/211)")
        slab = fn(element, size=size, a=a or _FCC_A[element], vacuum=vacuum)
    elif element in _HCP:
        if facet != "0001":
            raise ValueError(f"hcp facet {facet} unsupported (0001)")
        a0, c0 = _HCP[element]
        slab = hcp0001(element, size=size, a=a or a0, c=c0, vacuum=vacuum)
    elif element in _BCC:
        fn = {"110": bcc110, "100": bcc100}.get(facet)
        if fn is None:
            raise ValueError(f"bcc facet {facet} unsupported (110/100)")
        slab = fn(element, size=size, a=a or _BCC[element], vacuum=vacuum)
    else:
        raise ValueError(f"no lattice data for {element}; supported: "
                         f"{sorted(list(_FCC_A) + list(_HCP) + list(_BCC))}")
    slab.pbc = True
    slab.center(axis=2)
    print(f"[harness] {element}({facet}) slab {tuple(size)}: {len(slab)} atoms")
    return slab


def ontop_sites(slab):
    """Indices of the top-layer atoms."""
    tags = slab.get_tags()
    return [i for i in range(len(slab)) if tags[i] == 1]


def surface_symbols(slab):
    """Chemical symbols of the top layer (index-aligned with ontop_sites)."""
    return [slab[i].symbol for i in ontop_sites(slab)]


# binding atom at the origin, molecule pointing +z
_ADSORBATES = {
    "O": ("O", [[0, 0, 0]]),
    "H": ("H", [[0, 0, 0]]),
    "N": ("N", [[0, 0, 0]]),
    "CO": ("CO", [[0, 0, 0], [0, 0, 1.15]]),
    "NO": ("NO", [[0, 0, 0], [0, 0, 1.16]]),
    "N2": ("NN", [[0, 0, 0], [0, 0, 1.10]]),
    "H2O": ("OHH", [[0, 0, 0], [0.76, 0, 0.59], [-0.76, 0, 0.59]]),
    "NH3": ("NHHH", [[0, 0, 0], [0.94, 0, 0.38], [-0.47, 0.81, 0.38], [-0.47, -0.81, 0.38]]),
}
# gas-phase reference: (molecule, multiplier)
_GAS_REFERENCE = {"O": ("O2", 0.5), "H": ("H2", 0.5), "N": ("N2", 0.5), "CO": ("CO", 1.0),
                  "NO": ("NO", 1.0), "N2": ("N2", 1.0), "H2O": ("H2O", 1.0), "NH3": ("NH3", 1.0)}
_DEFAULT_HEIGHT = {"ontop": 1.9, "bridge": 1.5, "fcc": 1.3, "hcp": 1.3, "hollow": 1.3}


def make_adsorbate(name):
    """Atoms for a supported adsorbate with the binding atom at the origin."""
    if name not in _ADSORBATES:
        raise ValueError(f"unsupported adsorbate {name} in the lite harness; "
                         f"supported: {sorted(_ADSORBATES)}")
    syms, pos = _ADSORBATES[name]
    return _Atoms(syms, positions=pos)


_GAS_CACHE = {}


def gas_energy(formula, fmax=0.05, steps=100):
    """Gas-phase molecule energy (eV) in a 15 A box, positions-only relax. Cached."""
    if formula not in _GAS_CACHE:
        from ase.build import molecule as _molecule
        from ase.optimize import FIRE as _FIRE
        mol = _molecule(formula)
        mol.set_cell([15.0, 15.0, 15.0])
        mol.center()
        mol.pbc = True
        mol.calc = get_calculator()
        _FIRE(mol, logfile=None).run(fmax=fmax, steps=steps)
        _GAS_CACHE[formula] = float(mol.get_potential_energy())
        print(f"[harness] gas {formula}: {_GAS_CACHE[formula]:.3f} eV")
    return _GAS_CACHE[formula]


def default_scheme(adsorbate):
    return "gas"


def reference_energy(adsorbate, scheme=None):
    """E_ref in E_ads = E(slab+ads) - E(slab) - E_ref. Gas scheme only: the molecule
    itself, or 1/2 O2, 1/2 H2, 1/2 N2 for the atoms."""
    if scheme not in (None, "gas"):
        raise NotImplementedError(_REMOTE_ONLY.format(name=f"reference scheme '{scheme}'"))
    if adsorbate not in _GAS_REFERENCE:
        raise ValueError(f"no gas reference for {adsorbate}")
    molecule, factor = _GAS_REFERENCE[adsorbate]
    return factor * gas_energy(molecule)


def _site_position(slab, site):
    """(x, y, z_ref) for 'ontop'|'bridge'|'fcc'|'hcp'|'hollow', 'ontop:<atom index>',
    an atom index, or an (x, y) tuple in Angstrom."""
    pos = slab.get_positions()
    ztop = pos[ontop_sites(slab), 2].max()
    if isinstance(site, (int, _np.integer)):
        return pos[int(site), 0], pos[int(site), 1], pos[int(site), 2]
    if isinstance(site, (tuple, list)) and len(site) == 2:
        return float(site[0]), float(site[1]), ztop
    s = str(site)
    if s.startswith("ontop:"):
        k = int(s.split(":", 1)[1])
        return pos[k, 0], pos[k, 1], pos[k, 2]
    info = slab.info.get("adsorbate_info") or {}
    name = "fcc" if s == "hollow" else s
    if name not in info.get("sites", {}):
        if s == "ontop":
            k = ontop_sites(slab)[0]
            return pos[k, 0], pos[k, 1], pos[k, 2]
        raise ValueError(f"site '{s}' not defined for this facet; "
                         "use 'ontop:<atom index>' or an (x, y) tuple")
    xy = _np.array(info["sites"][name]) @ _np.array(info["cell"])
    return float(xy[0]), float(xy[1]), ztop


def add_adsorbate_at(slab, adsorbate="CO", site="ontop", height=None):
    """Copy of slab with `adsorbate` at `site`, binding atom `height` A above it."""
    ads = make_adsorbate(adsorbate)
    x, y, zref = _site_position(slab, site)
    kind = str(site).split(":")[0] if isinstance(site, str) else "ontop"
    if height is None:
        height = _DEFAULT_HEIGHT.get(kind, 1.8)
    ads.translate([x, y, zref + height])
    out = slab.copy()
    out += ads
    out.pbc = True
    out.set_tags(list(slab.get_tags()) + [0] * len(ads))
    out.info["adsorbate_indices"] = list(range(len(slab), len(out)))
    return out


def relax(atoms, fmax=0.1, steps=60):
    """Relax in place with FIRE, bottom half of the slab layers fixed. Returns the
    final energy (eV)."""
    from ase.constraints import FixAtoms as _FixAtoms
    from ase.optimize import FIRE as _FIRE
    tags = atoms.get_tags()
    if tags.max() > 0:
        n_layers = int(tags.max())
        atoms.set_constraint(_FixAtoms(
            indices=[i for i in range(len(atoms)) if tags[i] > n_layers - max(1, n_layers // 2)]))
    atoms.calc = get_calculator()
    _FIRE(atoms, logfile=None).run(fmax=fmax, steps=steps)
    e = float(atoms.get_potential_energy())
    fmax_final = float(_np.abs(atoms.get_forces()).max())
    print(f"[harness] relax {atoms.get_chemical_formula()}: E={e:.3f} eV, fmax={fmax_final:.3f}")
    return e


def adsorption_energy(slab, adsorbate="CO", site="ontop", height=None, fmax=0.1, steps=60,
                      scheme=None, clean_energy=None):
    """E_ads = E(slab+ads) - E(clean slab) - E_ref(adsorbate). Negative = exothermic.
    Returns dict: E_ads_eV, E_slab_eV, E_slab_ads_eV, E_ref_eV, scheme, site,
    adsorbate, atoms (relaxed slab+adsorbate), converged, fmax_final (eV/A)."""
    e_ref = reference_energy(adsorbate, scheme)
    e_slab = float(clean_energy) if clean_energy is not None else relax(slab.copy(), fmax, steps)
    sa = add_adsorbate_at(slab, adsorbate, site, height=height)
    e_sa = relax(sa, fmax=fmax, steps=steps)
    fmax_final = float(_np.abs(sa.get_forces()).max())
    e_ads = e_sa - e_slab - e_ref
    print(f"[harness] E_ads({adsorbate}@{site}) = {e_ads:.3f} eV  (fmax_final={fmax_final:.3f})")
    return {"E_ads_eV": float(e_ads), "E_slab_eV": e_slab, "E_slab_ads_eV": e_sa,
            "E_ref_eV": e_ref, "scheme": "gas", "site": str(site), "adsorbate": adsorbate,
            "atoms": sa, "converged": bool(fmax_final <= fmax), "fmax_final": fmax_final}


def site_scan(slab, adsorbate="CO", sites=("ontop", "bridge", "fcc", "hcp"), fmax=0.1, steps=60,
              scheme=None):
    """Adsorption energy at each site. Returns {site: E_ads_eV}; the clean slab is
    relaxed once and reused."""
    e_slab = relax(slab.copy(), fmax, steps)
    out = {}
    for s in sites:
        try:
            out[str(s)] = adsorption_energy(slab, adsorbate, s, fmax=fmax, steps=steps,
                                            scheme=scheme, clean_energy=e_slab)["E_ads_eV"]
        except ValueError as err:
            print(f"[harness] site {s} skipped: {err}")
    return out


def reaction_energy(products, reactants):
    """dE = sum(E_products) - sum(E_reactants) for lists of energies (eV)."""
    return float(sum(products) - sum(reactants))


def save_structure(atoms, filename="structure.extxyz"):
    """Write the structure without calculator, constraints or extra arrays."""
    out = atoms.copy()
    out.calc = None
    out.set_constraint()
    for key in [k for k in list(out.arrays) if k not in ("numbers", "positions")]:
        del out.arrays[key]
    _ase_write(filename, out)
    return filename


def _remote_only(name):
    def _stub(*args, **kwargs):
        raise NotImplementedError(_REMOTE_ONLY.format(name=name))
    _stub.__name__ = name
    _stub.__doc__ = f"Available through the CatAgent API only (not in the lite harness)."
    return _stub


build_alloy_slab = _remote_only("build_alloy_slab")
build_hea_slab = _remote_only("build_hea_slab")
build_rutile_slab = _remote_only("build_rutile_slab")
cus_sites = _remote_only("cus_sites")
bridge_o_sites = _remote_only("bridge_o_sites")
ontop_scan = _remote_only("ontop_scan")
sabatier_activity = _remote_only("sabatier_activity")
free_energy_correction = _remote_only("free_energy_correction")
