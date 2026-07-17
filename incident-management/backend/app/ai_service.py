"""Pluggable AI service for incident analysis.

The default implementation is a rule-based/heuristic ("mock") provider that
works fully offline with no API key. Swap in a real LLM provider by
implementing the AIProvider interface and registering it in `get_ai_service`.
"""
from __future__ import annotations

import re
from abc import ABC, abstractmethod

from .config import settings
from .models import Category, Severity
from .schemas import AIAnalysis


class AIProvider(ABC):
    @abstractmethod
    def analyze(self, title: str, description: str) -> AIAnalysis: ...

    @abstractmethod
    def summarize(self, title: str, description: str) -> str: ...

    @abstractmethod
    def suggest_resolution(self, title: str, description: str, category: Category) -> str: ...


# Keyword signals used by the rule-based provider.
_CATEGORY_KEYWORDS = {
    Category.security: [
        "breach", "attack", "unauthorized", "malware", "phishing", "vulnerability",
        "exploit", "ransomware", "ddos", "intrusion", "credential", "leak",
    ],
    Category.database: [
        "database", "db", "sql", "query", "deadlock", "replication", "postgres",
        "mysql", "mongo", "index", "migration", "corruption",
    ],
    Category.network: [
        "network", "dns", "latency", "packet", "firewall", "vpn", "routing",
        "connectivity", "bandwidth", "timeout", "unreachable",
    ],
    Category.infrastructure: [
        "server", "cpu", "memory", "disk", "kubernetes", "pod", "node", "cluster",
        "container", "vm", "load balancer", "scaling", "outage",
    ],
    Category.application: [
        "app", "service", "api", "exception", "bug", "crash", "500", "error",
        "endpoint", "deploy", "regression", "frontend", "backend",
    ],
}

_SEVERITY_KEYWORDS = {
    Severity.critical: [
        "down", "outage", "data loss", "breach", "cannot", "all users", "production down",
        "critical", "emergency", "ransomware", "corruption", "unavailable",
    ],
    Severity.high: [
        "failing", "degraded", "slow", "high error", "many users", "timeout",
        "spike", "urgent", "elevated", "partial outage",
    ],
    Severity.low: [
        "minor", "typo", "cosmetic", "occasional", "single user", "low priority",
        "documentation", "warning",
    ],
}


def _score(text: str, keywords: list[str]) -> int:
    return sum(1 for kw in keywords if kw in text)


class MockAIProvider(AIProvider):
    """Deterministic, offline rule-based analysis."""

    def _classify_category(self, text: str) -> Category:
        scores = {cat: _score(text, kws) for cat, kws in _CATEGORY_KEYWORDS.items()}
        best = max(scores, key=scores.get)
        return best if scores[best] > 0 else Category.other

    def _classify_severity(self, text: str) -> Severity:
        for sev in (Severity.critical, Severity.high, Severity.low):
            if _score(text, _SEVERITY_KEYWORDS[sev]) > 0:
                return sev
        return Severity.medium

    def summarize(self, title: str, description: str) -> str:
        desc = re.sub(r"\s+", " ", (description or "").strip())
        if not desc:
            return f"Incident reported: {title.strip()}."
        sentences = re.split(r"(?<=[.!?])\s+", desc)
        first = sentences[0] if sentences else desc
        summary = f"{title.strip()}: {first}".strip()
        if len(summary) > 240:
            summary = summary[:237].rstrip() + "..."
        return summary

    def suggest_resolution(self, title: str, description: str, category: Category) -> str:
        playbook = {
            Category.security: (
                "Isolate affected systems, rotate exposed credentials, review access "
                "logs for the impacted window, and engage the security on-call team."
            ),
            Category.database: (
                "Check active connections and slow queries, verify replication lag, "
                "review recent migrations, and restore from the latest healthy backup if "
                "data integrity is at risk."
            ),
            Category.network: (
                "Verify DNS resolution and routing, inspect firewall/VPN rules, run "
                "connectivity traces to the affected endpoints, and confirm upstream "
                "provider status."
            ),
            Category.infrastructure: (
                "Inspect CPU/memory/disk metrics, check node and pod health, scale out "
                "or restart unhealthy instances, and review recent infrastructure changes."
            ),
            Category.application: (
                "Review recent deployments and error logs, roll back the latest release "
                "if the error rate spiked after it, and add monitoring around the failing "
                "endpoint."
            ),
            Category.other: (
                "Gather more context from the reporter, reproduce the issue, and assign to "
                "the appropriate on-call team for triage."
            ),
        }
        return playbook.get(category, playbook[Category.other])

    def analyze(self, title: str, description: str) -> AIAnalysis:
        text = f"{title} {description}".lower()
        category = self._classify_category(text)
        severity = self._classify_severity(text)
        return AIAnalysis(
            severity=severity,
            category=category,
            summary=self.summarize(title, description),
            suggested_resolution=self.suggest_resolution(title, description, category),
        )


def get_ai_service() -> AIProvider:
    if settings.ai_provider == "mock":
        return MockAIProvider()
    # Register real providers (e.g. OpenAI/Azure) here in the future.
    return MockAIProvider()
