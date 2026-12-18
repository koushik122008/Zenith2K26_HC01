"""Database models: patients, assessments, audit log."""
from __future__ import annotations

from datetime import datetime

from sqlalchemy import JSON, Boolean, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


def now_local() -> datetime:
    """Naive local server time, consistent with arrival_ts values."""
    return datetime.now()


class Patient(Base):
    __tablename__ = "patients"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    visit_id: Mapped[str] = mapped_column(String(40), unique=True, index=True, nullable=False)
    patient_id: Mapped[str] = mapped_column(String(40), nullable=False)
    arrival_ts: Mapped[datetime] = mapped_column(DateTime, index=True, nullable=False, default=now_local)
    age_years: Mapped[int] = mapped_column(Integer, nullable=False)
    age_months: Mapped[int | None] = mapped_column(Integer, nullable=True)
    sex: Mapped[str] = mapped_column(String(10), nullable=False)
    pregnant: Mapped[str | None] = mapped_column(String(12), nullable=True)
    arrival_mode: Mapped[str] = mapped_column(String(40), nullable=False)
    bp_systolic: Mapped[float | None] = mapped_column(Float, nullable=True)
    bp_diastolic: Mapped[float | None] = mapped_column(Float, nullable=True)
    pulse_bpm: Mapped[float | None] = mapped_column(Float, nullable=True)
    temp_c: Mapped[float | None] = mapped_column(Float, nullable=True)
    spo2_pct: Mapped[float | None] = mapped_column(Float, nullable=True)
    chief_complaint: Mapped[str] = mapped_column(Text, nullable=False, default="")
    known_conditions: Mapped[str] = mapped_column(Text, nullable=False, default="")
    current_medications: Mapped[str] = mapped_column(Text, nullable=False, default="")
    source: Mapped[str] = mapped_column(String(30), nullable=False, default="registration")
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=now_local)

    assessments: Mapped[list["Assessment"]] = relationship(
        back_populates="patient", cascade="all, delete-orphan", order_by="Assessment.id",
    )

    def to_record(self) -> dict:
        return {
            "visit_id": self.visit_id, "age_years": self.age_years, "age_months": self.age_months,
            "sex": self.sex, "pregnant": self.pregnant, "arrival_mode": self.arrival_mode,
            "bp_systolic": self.bp_systolic, "bp_diastolic": self.bp_diastolic,
            "pulse_bpm": self.pulse_bpm, "temp_c": self.temp_c, "spo2_pct": self.spo2_pct,
            "chief_complaint": self.chief_complaint, "known_conditions": self.known_conditions,
            "current_medications": self.current_medications, "arrival_ts": self.arrival_ts.isoformat(),
        }


class Assessment(Base):
    __tablename__ = "assessments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    patient_id: Mapped[int] = mapped_column(ForeignKey("patients.id", ondelete="CASCADE"), index=True, nullable=False)
    visit_id: Mapped[str] = mapped_column(String(40), index=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=now_local)
    ml_level: Mapped[int | None] = mapped_column(Integer, nullable=True)
    ml_department: Mapped[str | None] = mapped_column(String(60), nullable=True)
    final_level: Mapped[int | None] = mapped_column(Integer, nullable=True)
    triage_level: Mapped[str] = mapped_column(String(12), nullable=False)  # "1".."5" or "ABSTAIN"
    level_name: Mapped[str] = mapped_column(String(40), nullable=False)
    department: Mapped[str] = mapped_column(String(60), nullable=False, default="")
    red_flags: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    red_flag_details: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    confidence: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    explanation: Mapped[str] = mapped_column(Text, nullable=False, default="")
    probabilities: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    emergency_probability: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    abstain: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    abstain_reason: Mapped[str] = mapped_column(Text, nullable=False, default="")
    override_applied: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    override_level: Mapped[int | None] = mapped_column(Integer, nullable=True)
    override_status: Mapped[str] = mapped_column(String(80), nullable=False, default="Rules checked - no override")
    rule_triggers: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    vital_warnings: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    vitals: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    vitals_summary: Mapped[str] = mapped_column(Text, nullable=False, default="")
    level_reasons: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    assessment_ms: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    model_version: Mapped[str] = mapped_column(String(40), nullable=False, default="")
    status: Mapped[str] = mapped_column(String(30), nullable=False, default="pending_confirmation", index=True)
    nurse_level: Mapped[int | None] = mapped_column(Integer, nullable=True)
    nurse_department: Mapped[str | None] = mapped_column(String(60), nullable=True)
    override_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    review_note: Mapped[str | None] = mapped_column(Text, nullable=True)
    reviewed_by: Mapped[str | None] = mapped_column(String(120), nullable=True)
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    patient: Mapped[Patient] = relationship(back_populates="assessments")


class AuditLog(Base):
    __tablename__ = "audit_log"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    visit_id: Mapped[str] = mapped_column(String(40), index=True, nullable=False)
    assessment_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    action: Mapped[str] = mapped_column(String(50), nullable=False)
    actor: Mapped[str] = mapped_column(String(120), nullable=False)
    details: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=now_local)
