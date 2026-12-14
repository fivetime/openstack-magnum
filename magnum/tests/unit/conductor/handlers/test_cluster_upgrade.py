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

from unittest import mock

from magnum.common import exception
from magnum.conductor.handlers import cluster_conductor
from magnum.objects import fields
from magnum.tests import fake_notifier
from magnum.tests.unit.db import base as db_base
from magnum.tests.unit.objects import utils as obj_utils

STATUS = fields.ClusterStatus


class TestClusterUpgrade(db_base.DbTestCase):

    def setUp(self):
        super(TestClusterUpgrade, self).setUp()
        self.handler = cluster_conductor.Handler()
        self.cluster = obj_utils.create_test_cluster(
            self.context, status=STATUS.CREATE_COMPLETE)
        self.driver = mock.MagicMock()
        p = mock.patch('magnum.drivers.common.driver.Driver.get_driver',
                       return_value=self.driver)
        p.start()
        self.addCleanup(p.stop)
        self.addCleanup(fake_notifier.reset)

    def _upgrade(self):
        self.handler.cluster_upgrade(
            self.context, self.cluster, mock.sentinel.template, None,
            self.cluster.default_ng_worker)
        self.cluster.refresh()

    def test_retry_after_failure(self):
        self.driver.upgrade_cluster.side_effect = RuntimeError('no answer')
        self.assertRaises(RuntimeError, self._upgrade)
        self.cluster.refresh()
        worker = self.cluster.default_ng_worker
        for obj in (self.cluster, worker):
            self.assertEqual(STATUS.UPDATE_FAILED, obj.status)
            self.assertEqual('no answer', obj.status_reason)

        self.driver.upgrade_cluster.side_effect = None
        self._upgrade()
        worker = self.cluster.default_ng_worker
        for obj in (self.cluster, worker):
            self.assertEqual(STATUS.UPDATE_IN_PROGRESS, obj.status)
            self.assertIsNone(obj.status_reason)

    def test_statuses_without_upgrade(self):
        for status in (STATUS.CREATE_IN_PROGRESS, STATUS.CREATE_FAILED,
                       STATUS.UPDATE_IN_PROGRESS, STATUS.DELETE_IN_PROGRESS,
                       STATUS.DELETE_FAILED):
            self.cluster.status = status
            self.cluster.save()
            self.assertRaises(exception.NotSupported, self._upgrade)
            self.cluster.refresh()
            self.assertEqual(status, self.cluster.status)
        self.driver.upgrade_cluster.assert_not_called()
