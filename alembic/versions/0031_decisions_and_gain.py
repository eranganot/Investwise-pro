"""decisions + transactions.gain_ils -- the trade-quality plan's storage (PR 176.0)

Two additions, both read by nothing until the next PRs (D17):

* ``transactions.gain_ils`` -- the signed realised gain of a Sell leg in ILS.
  The ledger kept the tax a sale paid but not its gain, so a losing sale left no
  number behind and could offset nothing (BACKLOG T1; owner 2026-12-06: "the
  model should offset gains and losses"). Nullable: legs written before PR 176.1
  have none, and the year's tax account reads their gain back from their tax.
* ``decisions`` -- one row per accepted card (PR 176.2, the decision journal):
  what was decided, by which card family, under which plan, with its legs and
  the benchmark at that moment, and later its score at +5/+20/+60 trading days.
  The trade review of 2026-12-06 had to rebuild all of this by hand.

ADD-ONLY and GUARDED like 0028/0030: `0001_initial` builds from the current ORM
metadata, so on a fresh database both already exist when this runs. The column
is MIRRORED into main.py's ADD COLUMN list.

Revision ID: 0031_decisions_and_gain
Revises: 0030_card_sightings
Create Date: 2026-12-06
"""
import sqlalchemy as sa
from alembic import op

revision = "0031_decisions_and_gain"
down_revision = "0030_card_sightings"
branch_labels = None
depends_on = None

_DECISIONS = "decisions"


def _txn_columns(bind) -> set:
    insp = sa.inspect(bind)
    if "transactions" not in insp.get_table_names():
        return set()
    return {c["name"] for c in insp.get_columns("transactions")}


def upgrade() -> None:
    bind = op.get_bind()
    have = _txn_columns(bind)
    if have and "gain_ils" not in have:
        op.add_column("transactions", sa.Column("gain_ils", sa.Numeric(20, 6), nullable=True))
    if _DECISIONS in sa.inspect(bind).get_table_names():
        return
    op.create_table(
        _DECISIONS,
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("subject", sa.String(length=255), nullable=False),
        sa.Column("card_id", sa.String(length=64), nullable=False, server_default=""),
        sa.Column("kind", sa.String(length=40), nullable=False, server_default=""),
        sa.Column("family", sa.String(length=24), nullable=False, server_default=""),
        sa.Column("title", sa.String(length=200), nullable=False, server_default=""),
        sa.Column("reason", sa.String(length=500), nullable=False, server_default=""),
        sa.Column("plan_version", sa.String(length=64), nullable=True),
        sa.Column("decided_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("legs", sa.JSON(), nullable=True),
        sa.Column("benchmark", sa.JSON(), nullable=True),
        sa.Column("scores", sa.JSON(), nullable=True),
        sa.Column("scored_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True),
                  server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True),
                  server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_decisions_subject", _DECISIONS, ["subject"])
    op.create_index("ix_decisions_decided_at", _DECISIONS, ["decided_at"])


def downgrade() -> None:
    bind = op.get_bind()
    if _DECISIONS in sa.inspect(bind).get_table_names():
        op.drop_index("ix_decisions_decided_at", table_name=_DECISIONS)
        op.drop_index("ix_decisions_subject", table_name=_DECISIONS)
        op.drop_table(_DECISIONS)
    if "gain_ils" in _txn_columns(bind):
        op.drop_column("transactions", "gain_ils")
