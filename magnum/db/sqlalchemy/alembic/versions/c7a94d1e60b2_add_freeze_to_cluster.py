#    Licensed under the Apache License, Version 2.0 (the "License"); you may
#    not use this file except in compliance with the License. You may obtain
#    a copy of the License at
#
#         http://www.apache.org/licenses/LICENSE-2.0
#
#    Unless required by applicable law or agreed to in writing, software
#    distributed under the License is distributed on an "AS IS" BASIS, WITHOUT
#    WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied. See the
#    License for the specific language governing permissions and limitations
#    under the License.
"""add freeze to cluster

Revision ID: c7a94d1e60b2
Revises: bc0efa38e6d6
Create Date: 2026-12-12 00:00:00.000000

"""

# revision identifiers, used by Alembic.
revision = 'c7a94d1e60b2'
down_revision = 'bc0efa38e6d6'

from alembic import op  # noqa: E402
import sqlalchemy as sa  # noqa: E402

from magnum.db.sqlalchemy import models  # noqa: E402


def upgrade():
    op.add_column(
        'cluster',
        sa.Column('freeze', models.JSONEncodedDict(), nullable=True),
    )
