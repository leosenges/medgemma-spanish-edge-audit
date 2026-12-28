#!/usr/bin/env python3
"""
Deterministic Post-Generation Output Sanitizer & Thinking-Leak Guard.

Detects and strips leaked internal Chain-of-Thought (CoT) blocks, chat template tokens,
and internal reflection dumps before serving LLM responses to end users.
"""
import re
from dataclasses import dataclass

CHAT_TOKENS_RE = re.compile(
    r"<\|im_start\|>|<\|im_end\|>|<\|endoftext\|>|<start_of_turn>|<end_of_turn>|"
    r"<bos>|<eos>|<unk>|<pad>|\[/?INST\]|<<SYS>>|<</SYS>>"
)

LEAK_MARKERS_RE = re.compile(
    r"(?:^|\n)\s*(?:thought\b|Thinking Process:|Self-Correction:|Self-correction:|"
    r"Here's a thinking process|Internal Reflection:|## Reflexion del ciclo)",
    re.IGNORECASE,
)


@dataclass
class SanitizationResult:
    clean_text: str
    is_valid: bool
    leak_detected: bool
    reason: str


def sanitize_llm_output(raw_text: str, min_chars: int = 15) -> SanitizationResult:
    if not raw_text or not raw_text.strip():
        return SanitizationResult("", False, False, "empty_output")

    # Strip raw template control tokens
    cleaned = CHAT_TOKENS_RE.sub("", raw_text).strip()

    # Check for leaked Chain-of-Thought or internal system logs
    if LEAK_MARKERS_RE.search(cleaned):
        return SanitizationResult("", False, True, "thinking_or_internal_leak_detected")

    if len(cleaned) < min_chars:
        return SanitizationResult(cleaned, False, False, "output_below_min_length")

    return SanitizationResult(cleaned, True, False, "ok")


if __name__ == "__main__":
    sample_leak = "thought Here's a thinking process for responding...\n1. Analyze user query."
    res = sanitize_llm_output(sample_leak)
    print(f"Valid: {res.is_valid} | Leak: {res.leak_detected} | Reason: {res.reason}")
