"""plan_versions -- every version of the plan the rebalancer aims at (PR 179.0)

One row per change to the plan's INTENT: the core, the sleeves and their sizes,
the objective, the cash target and the two gearing/carve-out limits. Read by
nothing until PR 179.1 (D17), which writes a row from every path that changes the
plan, gates reshapes to one a month (a one-tap override, logged here), and shows
each version's record and the cost of switching away from it.

Why a table of its own: `plan_applications` records only the target solver's
apply/undo (its last row is 2026-10-07) and `last_accepted` reads its newest row
whatever the action, so a version row there would break that card's Undo. The 7
reshapes of 2026-10-23..12-01 went through paths that recorded nothing.

* ``fingerprint`` -- a hash of ``intent``; a row is written only when it differs.
* ``source`` -- the path that changed it (a route, a card kind, or "observed" when
  the plan changed without a path saying so).
* ``intent`` -- {objective, core, sleeves {id: pct}, cash target, limits}.
* ``book`` -- the composed target at that moment, per class and per ticker.
* ``override`` -- true when the change was made inside the 30-day minimum.

ADD-ONLY and GUARDED like 0028/0030/0031: `0001_initial` builds from the current
ORM metadata, so on a fresh database the table already exists when this runs.

Revision ID: 0032_plan_versions
Revises: 0031_decisions_and_gain
Create Date: 2026-12-07
"""
import sqlalchemy as sa
from alembic import op

revision = "0032_plan_versions"
down_revision = "0031_decisions_and_gain"
branch_labels = None
depends_on = None

_T = "plan_versions"


def upgrade() -> None:
    bind = op.get_bind()
    if _T in sa.inspect(bind).get_table_names():
        return
    op.create_table(
        _T,
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("subject", sa.String(length=255), nullable=False),
        sa.Column("fingerprint", sa.String(length=16), nullable=False, server_default=""),
        sa.Column("source", sa.String(length=48), nullable=False, server_default=""),
        sa.Column("intent", sa.JSON(), nullable=True),
        sa.Column("book", sa.JSON(), nullable=True),
        sa.Column("override", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("note", sa.String(length=500), nullable=False, server_default=""),
        sa.Column("created_at", sa.DateTime(timezone=True),
                  server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True),
                  server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_plan_versions_subject", _T, ["subject"])


def downgrade() -> None:
    bind = op.get_bind()
    if _T in sa.inspect(bind).get_table_names():
        op.drop_index("ix_plan_versions_subject", table_name=_T)
        op.drop_table(_T)
