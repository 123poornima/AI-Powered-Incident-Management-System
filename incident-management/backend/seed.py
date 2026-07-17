"""Seed the database with sample incidents (runs AI analysis on each)."""
from app.database import Base, SessionLocal, engine
from app.models import Incident, Status
from app.ai_service import get_ai_service

SAMPLES = [
    ("Production API returning 500 errors for all users",
     "After the 2pm deploy, the checkout endpoint crashes with an unhandled exception. All users are affected and cannot complete purchases."),
    ("Database replication lag increasing",
     "The primary Postgres replica is falling behind by several minutes. Slow queries are piling up and some reads are stale."),
    ("Suspicious unauthorized login attempts detected",
     "Security monitoring flagged repeated failed logins from unknown IPs, followed by a successful login using leaked credentials."),
    ("High latency on the payments network path",
     "Users in the EU region report intermittent timeouts. DNS resolution looks fine but packet latency to the payment provider is elevated."),
    ("Kubernetes pods crash-looping on the orders service",
     "Several pods are restarting due to out-of-memory kills. CPU and memory on the nodes are near capacity after the last scaling change."),
    ("Minor typo on the dashboard footer",
     "The copyright year shows 2019. Cosmetic only, single low-priority report."),
]


def run():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    ai = get_ai_service()
    try:
        if db.query(Incident).count() > 0:
            print("Incidents already exist; skipping seed.")
            return
        for title, desc in SAMPLES:
            a = ai.analyze(title, desc)
            db.add(Incident(
                title=title, description=desc,
                severity=a.severity, category=a.category,
                ai_summary=a.summary, ai_suggested_resolution=a.suggested_resolution,
                status=Status.open,
            ))
        db.commit()
        print(f"Seeded {len(SAMPLES)} incidents.")
    finally:
        db.close()


if __name__ == "__main__":
    run()
