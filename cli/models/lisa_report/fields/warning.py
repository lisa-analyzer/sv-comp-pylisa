# Standard library imports
import re
from dataclasses import dataclass


@dataclass
class Warning:
    """
    Represents a 'warning' field of a LiSA's 'report' JSON file. The checker of pylisa tells in the message whether
    a warning is possible (see is_possible_warning), and the verification of warnings then might confirm it
    (definite) or refute it (refuted: it is a false alarm).
    """

    message: str
    definite: bool = False
    refuted: bool = False
    # why the verification confirmed, refuted, or left possible the warning, if known
    explanation: str | None = None

    def __init__(self, message, definite=False, refuted=False, explanation=None, verification=None, **_):
        self.message = message
        self.definite = bool(definite)
        self.refuted = bool(refuted)
        self.explanation = explanation
        # newer versions of LiSA nest the verdict of the verification in a separate object, whose outcome is one of
        # "confirmed", "possible" and "refuted"
        if verification:
            outcome = verification.get("outcome")
            self.definite = outcome == "confirmed"
            self.refuted = outcome == "refuted"
            self.explanation = verification.get("explanation", explanation)

    def extract_warning(self) -> str:
        """
        Extracts the analysis warning (e.g. how assertion holds, etc.)
        """

        if not self.message:
            return ""
        # older versions of LiSA prefix the message with its location and its tag (e.g. [STATEMENT]), while newer
        # ones write them in separate fields
        match = re.search(r"\[[A-Z]+\]\s*(.*)$", self.message)
        return match.group(1) if match else self.message

    def is_possible_warning(self) -> bool:
        """
        Whether the warning is possible: the verification of warnings did not confirm it (a definite warning is
        confirmed, a refuted one is a false alarm, and any other one is possible, whatever its message says)
        """
        return not self.definite

    def is_assertion_safety_warning(self) -> bool:
        return "ASSERTIONS" in self.extract_warning()

    def is_dynamic_typing_warning(self) -> bool:
        return "TYPING" in self.extract_warning()

    def is_arithmetic_warning(self) -> bool:
        return "ARITHMETIC" in self.extract_warning()

    def is_data_lookup_warning(self) -> bool:
        return "LOOKUP" in self.extract_warning()
