"""ptconcrete - post-tensioned concrete design toolkit.

Internal unit system (used everywhere unless a function says otherwise):

* length along the member ........ m
* section dimensions / CGS ....... mm at the input boundary, converted to m internally
* force .......................... kN
* moment ......................... kN*m
* stress ......................... MPa (N/mm^2)
* distributed load ............... kN/m

Sign conventions:

* x runs from the left end of the member to the right end.
* CGS (centre of gravity of prestressing steel) is measured upward from the soffit.
* Tendon eccentricity e is positive when the tendon lies BELOW the section centroid.
* Bending moment is positive when SAGGING (bottom fibre in tension).
* Concrete stress is positive in TENSION, negative in compression.
* Distributed loads are positive DOWNWARD; tendon equivalent loads are reported
  as positive UPWARD (``w_up``) because that is how designers talk about balancing.
"""

__version__ = "0.3.0"

from .materials import Concrete, Strand, STRANDS  # noqa: F401
from .section import RectangularSection, TSection  # noqa: F401
from .geometry import SpanProfile, TendonProfile, build_profile  # noqa: F401
from .model import Model, load_model  # noqa: F401
from .analysis.run import analyse  # noqa: F401
