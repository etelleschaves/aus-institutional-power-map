"""Source adapters for authoritative Australian institutional records."""

from .apra_rse import ApraRseAdapter
from .apra_governance import ApraGovernanceAdapter
from .apra_mysuper import ApraMySuperAdapter
from .apra_performance_results import ApraPerformanceResults2021Adapter
from .treasury_consultation import TreasuryConsultationAdapter
from .treasury_capture import TreasuryConsultationCaptureAdapter
from .policy_document import PolicyDocumentAdapter
from .austender_contracts import AustenderContractNoticeAdapter

__all__ = [
    "ApraGovernanceAdapter",
    "ApraMySuperAdapter",
    "ApraPerformanceResults2021Adapter",
    "ApraRseAdapter",
    "PolicyDocumentAdapter",
    "TreasuryConsultationCaptureAdapter",
    "TreasuryConsultationAdapter",
    "AustenderContractNoticeAdapter",
]
