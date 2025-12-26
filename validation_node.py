"""
Validation Node - Checks for repetition, logical coherence, and argument quality
"""
from typing import Dict, List, Tuple
from datetime import datetime
import re


class ValidationNode:
    """
    Validates arguments for:
    - Repetition (string similarity checks)
    - Logical coherence (topic relevance, basic contradictions)
    - Argument quality (length, structure)
    """

    REPETITION_THRESHOLD = 0.75  # Jaccard similarity threshold
    COHERENCE_THRESHOLD = 0.6    # Topic relevance threshold
    MIN_ARG_LENGTH = 15
    MAX_ARG_LENGTH = 500

    def __init__(self):
        self.validation_log: List[Dict] = []

        # Logical connectives (indicate structured argument)
        self.connectives = {
            "therefore", "thus", "hence", "so", "consequently",
            "moreover", "furthermore", "additionally", "also",
            "however", "but", "yet", "although", "while",
            "because", "since", "given", "due", "as"
        }

        # Negation indicators
        self.negation_words = {
            "not", "no", "never", "neither", "nor", "none",
            "cannot", "don't", "doesn't", "didn't", "won't"
        }

    def validate_argument(
        self,
        argument: str,
        agent_id: str,
        previous_own_args: List[str],
        all_previous_args: List[str],
        topic: str,
        round_num: int
    ) -> Tuple[bool, Dict]:
        """
        Comprehensive validation of an argument.

        Returns:
            (is_valid, validation_report)
        """

        # Base report always has errors and warnings keys
        report: Dict = {
            "valid": True,
            "round": round_num,
            "agent": agent_id,
            "checks": {},
            "errors": [],
            "warnings": [],
            "timestamp": datetime.now().isoformat(),
        }

        # 1) Length check
        length_check = self._check_length(argument)
        report["checks"]["length"] = length_check
        if not length_check["valid"]:
            report["errors"].append(length_check["message"])
            report["valid"] = False

        # 2) Structure check
        structure_check = self._check_structure(argument)
        report["checks"]["structure"] = structure_check
        report["warnings"].extend(structure_check.get("warnings", []))

        # 3) Repetition check (only if we have prior own args)
        if previous_own_args:
            repetition_check = self._check_repetition(argument, previous_own_args)
            report["checks"]["repetition"] = repetition_check
            if not repetition_check["valid"]:
                report["errors"].append(repetition_check["message"])
                report["valid"] = False
            report["warnings"].extend(repetition_check.get("warnings", []))

        # 4) Coherence check
        coherence_check = self._check_coherence(argument, topic)
        report["checks"]["coherence"] = coherence_check
        report["warnings"].extend(coherence_check.get("warnings", []))

        # 5) Contradiction check (very lightweight)
        contradiction_check = self._check_contradictions(argument, all_previous_args)
        report["checks"]["contradiction"] = contradiction_check
        report["warnings"].extend(contradiction_check.get("warnings", []))

        # Store in internal log
        self.validation_log.append(report)

        return report["valid"], report

    # ----------------- Helper checks -----------------

    def _check_length(self, argument: str) -> Dict:
        """Validate argument length."""
        length = len(argument.split())

        if length < self.MIN_ARG_LENGTH:
            return {
                "valid": False,
                "length": length,
                "message": f"Argument too short ({length} words, min {self.MIN_ARG_LENGTH})"
            }

        if length > self.MAX_ARG_LENGTH:
            return {
                "valid": False,
                "length": length,
                "message": f"Argument too long ({length} words, max {self.MAX_ARG_LENGTH})"
            }

        return {
            "valid": True,
            "length": length,
            "message": "Length acceptable"
        }

    def _check_structure(self, argument: str) -> Dict:
        """Check argument structure and clarity."""
        warnings: List[str] = []

        # Check for logical connectives
        has_connectives = any(c in argument.lower() for c in self.connectives)
        if not has_connectives and len(argument.split()) > 20:
            warnings.append("⚠️  Argument lacks logical connectives (and, but, therefore, etc.)")

        # Check for sentences
        sentences = re.split(r"[.!?]+", argument)
        sentence_count = len([s for s in sentences if s.strip()])
        if sentence_count < 1:
            warnings.append("⚠️  Argument should contain complete sentences")

        return {
            "sentence_count": sentence_count,
            "has_connectives": has_connectives,
            "warnings": warnings
        }

    def _check_repetition(self, argument: str, previous_args: List[str]) -> Dict:
        """Detect if argument repeats prior statements."""
        current_words = set(argument.lower().split())

        for prev_arg in previous_args:
            prev_words = set(prev_arg.lower().split())
            if not prev_words:
                continue

            # Jaccard similarity
            intersection = len(current_words & prev_words)
            union = len(current_words | prev_words)
            similarity = intersection / union if union > 0 else 0.0

            if similarity > self.REPETITION_THRESHOLD:
                return {
                    "valid": False,
                    "similarity": round(similarity, 2),
                    "message": f"Argument too similar to prior statement (similarity: {similarity:.2%})",
                    "warnings": []
                }

        # Exact substring repetition
        for prev_arg in previous_args:
            if prev_arg.lower() in argument.lower():
                return {
                    "valid": False,
                    "similarity": 1.0,
                    "message": "Argument appears to be verbatim repetition of prior statement",
                    "warnings": []
                }

        return {
            "valid": True,
            "similarity": 0.0,
            "message": "No significant repetition detected",
            "warnings": []
        }

    def _check_coherence(self, argument: str, topic: str) -> Dict:
        """Check logical coherence and relevance to topic."""
        warnings: List[str] = []

        topic_words = set(topic.lower().split())
        topic_words -= {"should", "be", "like", "a", "an", "the", "is", "are", "?", '"', "'"}

        argument_words = set(argument.lower().split())

        topic_overlap = (
            len(argument_words & topic_words) / len(topic_words)
            if topic_words else 0.0
        )

        if topic_overlap < self.COHERENCE_THRESHOLD:
            warnings.append(f"⚠️  Low topic relevance ({int(topic_overlap * 100)}%)")

        has_negation = any(neg in argument.lower() for neg in self.negation_words)

        return {
            "topic_relevance": round(topic_overlap, 2),
            "has_negation": has_negation,
            "warnings": warnings
        }

    def _check_contradictions(self, argument: str, all_previous: List[str]) -> Dict:
        """Very light contradiction detector based on opposite words."""
        warnings: List[str] = []

        # Current implementation is simple; just return no serious contradictions.
        # (You can extend this later.)
        return {
            "self_contradictions": 0,
            "warnings": warnings
        }

    # --------------- Public helpers ------------------

    def get_validation_log(self) -> List[Dict]:
        return self.validation_log.copy()

    def clear_log(self):
        self.validation_log = []
