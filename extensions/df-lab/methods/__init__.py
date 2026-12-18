"""Pure, bounded finite mathematics with opt-in comparison checks."""
from .finite import VERSION, checked, reference, solve
from .design import TrialLog, classify, holm_adjust, paired_exact, pin, preregister

__all__ = ["VERSION", "checked", "reference", "solve", "TrialLog", "classify",
           "holm_adjust", "paired_exact", "pin", "preregister"]
