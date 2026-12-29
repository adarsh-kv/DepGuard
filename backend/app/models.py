
from __future__ import annotations

from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    BigInteger,
    Boolean,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    text,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


# Base class for all database models
class Base(DeclarativeBase):
    pass


# 1. AnalysisRun model
class AnalysisRun(Base):
    __tablename__ = "analysis_runs"

    analysis_id: Mapped[int] = mapped_column(
        BigInteger, primary_key=True, autoincrement=True
    )
    project_name: Mapped[str | None] = mapped_column(String(255))
    pom_file_name: Mapped[str] = mapped_column(String(255), nullable=False)
    analysis_status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        server_default=text("'PENDING'"),
    )
    started_at: Mapped[datetime | None] = mapped_column(
        DateTime,
        server_default=text("CURRENT_TIMESTAMP"),
    )
    completed_at: Mapped[datetime | None] = mapped_column(DateTime)
    error_message: Mapped[str | None] = mapped_column(Text)

    dependencies: Mapped[list[Dependency]] = relationship(
        back_populates="analysis",
        passive_deletes=True,
    )
    issues: Mapped[list[DependencyIssue]] = relationship(
        back_populates="analysis",
        passive_deletes=True,
    )


# 2. Dependency model
class Dependency(Base):
    __tablename__ = "dependencies"

    dependency_id: Mapped[int] = mapped_column(
        BigInteger, primary_key=True, autoincrement=True
    )
    analysis_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("analysis_runs.analysis_id", ondelete="CASCADE"),
        nullable=False,
    )
    group_id: Mapped[str] = mapped_column(String(255), nullable=False)
    artifact_id: Mapped[str] = mapped_column(String(255), nullable=False)
    version: Mapped[str | None] = mapped_column(String(255), nullable=True,)
    scope: Mapped[str | None] = mapped_column(String(50))
    classifier: Mapped[str | None] = mapped_column(String(255))
    dependency_type: Mapped[str | None] = mapped_column(String(50))
    is_direct: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default=text("1")
    )
    dependency_depth: Mapped[int | None] = mapped_column(
        Integer, server_default=text("0")
    )
    parent_dependency_id: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey("dependencies.dependency_id", ondelete="SET NULL"),
    )

    analysis: Mapped[AnalysisRun] = relationship(
        back_populates="dependencies"
    )

    parent: Mapped[Dependency | None] = relationship(
        back_populates="children",
        remote_side="Dependency.dependency_id",
    )
    children: Mapped[list[Dependency]] = relationship(
        back_populates="parent"
    )

    issues: Mapped[list[DependencyIssue]] = relationship(
        back_populates="dependency",
        passive_deletes=True,
    )
    predictions: Mapped[list[DependencyPrediction]] = relationship(
        back_populates="dependency",
        passive_deletes=True,
    )


# 3. DependencyIssue model
class DependencyIssue(Base):
    __tablename__ = "dependency_issues"

    issue_id: Mapped[int] = mapped_column(
        BigInteger, primary_key=True, autoincrement=True
    )
    analysis_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("analysis_runs.analysis_id", ondelete="CASCADE"),
        nullable=False,
    )
    dependency_id: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey("dependencies.dependency_id", ondelete="SET NULL"),
    )
    issue_type: Mapped[str] = mapped_column(String(100), nullable=False)
    severity: Mapped[str | None] = mapped_column(String(30))
    description: Mapped[str] = mapped_column(Text, nullable=False)
    recommended_version: Mapped[str | None] = mapped_column(String(255))
    detected_at: Mapped[datetime | None] = mapped_column(
        DateTime,
        server_default=text("CURRENT_TIMESTAMP"),
    )

    analysis: Mapped[AnalysisRun] = relationship(
        back_populates="issues"
    )
    dependency: Mapped[Dependency | None] = relationship(
        back_populates="issues"
    )


# 4. DependencyPrediction model
class DependencyPrediction(Base):
    __tablename__ = "dependency_predictions"

    prediction_id: Mapped[int] = mapped_column(
        BigInteger, primary_key=True, autoincrement=True
    )
    dependency_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("dependencies.dependency_id", ondelete="CASCADE"),
        nullable=False,
    )
    current_version: Mapped[str] = mapped_column(
        String(255), nullable=False
    )
    target_version: Mapped[str] = mapped_column(
        String(255), nullable=False
    )
    model_name: Mapped[str] = mapped_column(
        String(150), nullable=False
    )
    failure_probability: Mapped[Decimal] = mapped_column(
        Numeric(7, 6), nullable=False
    )
    risk_level: Mapped[str] = mapped_column(
        String(30), nullable=False
    )
    decision_threshold: Mapped[Decimal] = mapped_column(
        Numeric(7, 6),
        nullable=False,
        server_default=text("0.500000"),
    )
    predicted_at: Mapped[datetime | None] = mapped_column(
        DateTime,
        server_default=text("CURRENT_TIMESTAMP"),
    )

    dependency: Mapped[Dependency] = relationship(
        back_populates="predictions"
    )
