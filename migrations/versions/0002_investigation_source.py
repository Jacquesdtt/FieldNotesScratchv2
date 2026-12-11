"""Link a personal investigation to its original logbook question."""

from alembic import op

revision = "0002"
down_revision = "0001"


def upgrade():
    # SQLite accepts the nullable foreign key inline when adding a column.
    op.execute(
        "ALTER TABLE entries ADD COLUMN started_investigation_id INTEGER "
        "REFERENCES investigations(id)"
    )
    op.create_index(
        "ix_entries_started_investigation_id", "entries", ["started_investigation_id"], unique=True
    )


def downgrade():
    op.drop_index("ix_entries_started_investigation_id", table_name="entries")
    op.drop_column("entries", "started_investigation_id")
