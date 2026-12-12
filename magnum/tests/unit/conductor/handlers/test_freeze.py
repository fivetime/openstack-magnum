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
from magnum.conductor.handlers import ca_conductor
from magnum.conductor.handlers import cluster_conductor
from magnum.conductor.handlers import credential_conductor
from magnum.conductor.handlers import nodegroup_conductor
from magnum import objects
from magnum.objects import fields
from magnum.tests import fake_notifier
from magnum.tests.unit.db import base as db_base
from magnum.tests.unit.objects import utils as obj_utils

STATUS = fields.ClusterStatus


class TestFreeze(db_base.DbTestCase):

    def setUp(self):
        super(TestFreeze, self).setUp()
        self.handler = cluster_conductor.Handler()
        self.cluster = obj_utils.create_test_cluster(
            self.context, status=STATUS.CREATE_COMPLETE)
        self.driver = mock.MagicMock()
        self.driver.freeze_cluster.side_effect = (
            lambda ctx, cluster, reason: self._mark(cluster, 'FREEZING'))
        self.driver.unfreeze_cluster.side_effect = (
            lambda ctx, cluster: self._mark(cluster, 'UNFREEZING'))
        p = mock.patch('magnum.drivers.common.driver.Driver.get_driver',
                       return_value=self.driver)
        p.start()
        self.addCleanup(p.stop)
        self.addCleanup(fake_notifier.reset)

    @staticmethod
    def _mark(cluster, status):
        cluster.freeze = {'status': status, 'at': 'now', 'changed_at': 'now'}
        cluster.save()

    def _event_types(self):
        return [n.event_type for n in fake_notifier.NOTIFICATIONS]

    def test_freeze_and_unfreeze(self):
        uuid = self.cluster.uuid
        self.handler.cluster_freeze(self.context, uuid, reason='unpaid')
        self.driver.freeze_cluster.assert_called_once_with(
            self.context, mock.ANY, reason='unpaid')
        # Again: nothing changes, so there is nothing to tell.
        self.handler.cluster_freeze(self.context, uuid, reason='unpaid')
        self.assertEqual(['magnum.cluster.freeze'], self._event_types())

        self.handler.cluster_unfreeze(self.context, uuid)
        self.driver.unfreeze_cluster.assert_called_once_with(
            self.context, mock.ANY)
        self.assertEqual(['magnum.cluster.freeze', 'magnum.cluster.unfreeze'],
                         self._event_types())
        payload = fake_notifier.NOTIFICATIONS[-1].payload
        self.assertEqual('pending', payload['outcome'])
        content = payload['target']['attachments'][0]['content']
        self.assertEqual('UNFREEZING', content['freeze_status'])

    def test_driver_without_freeze(self):
        self.driver.freeze_cluster.side_effect = NotImplementedError()
        self.assertRaises(exception.NotSupported, self.handler.cluster_freeze,
                          self.context, self.cluster.uuid)

    def test_status_that_can_not_be_frozen(self):
        for status, stack_id in ((STATUS.DELETE_IN_PROGRESS, 'kube-1'),
                                 (STATUS.CREATE_IN_PROGRESS, None)):
            self.cluster.status = status
            self.cluster.stack_id = stack_id
            self.cluster.save()
            for method in (self.handler.cluster_freeze,
                           self.handler.cluster_unfreeze):
                self.assertRaises(exception.ClusterFreezeNotAllowed, method,
                                  self.context, self.cluster.uuid)

    def test_status_that_hangs_can_be_frozen(self):
        for status in (STATUS.CREATE_IN_PROGRESS, STATUS.UPDATE_IN_PROGRESS,
                       STATUS.UPDATE_FAILED, STATUS.DELETE_FAILED):
            self.cluster.status = status
            self.cluster.save()
            self.handler.cluster_freeze(self.context, self.cluster.uuid)
        self.assertEqual(4, self.driver.freeze_cluster.call_count)

    def test_change_that_was_on_its_way(self):
        # The object in the message still says that it isn't frozen.
        self._mark(objects.Cluster.get_by_uuid(self.context,
                                               self.cluster.uuid), 'FREEZING')
        self.assertIsNone(self.cluster.freeze_status)
        ng = mock.MagicMock()
        node_groups = nodegroup_conductor.Handler()
        calls = [
            (self.handler.cluster_update, 4, None, None),
            (self.handler.cluster_resize, 4, [], ng),
            (self.handler.cluster_upgrade, mock.MagicMock(), 1, ng),
            (node_groups.nodegroup_create, ng),
            (node_groups.nodegroup_update, ng),
            (node_groups.nodegroup_delete, ng),
            (ca_conductor.Handler().rotate_ca_certificate,),
            (credential_conductor.Handler().credential_rotate,),
        ]
        for method, *args in calls:
            self.assertRaises(exception.ClusterFrozen, method, self.context,
                              self.cluster, *args)
        self.assertEqual([], self.driver.method_calls)
        self.cluster.refresh()
        self.assertEqual(STATUS.CREATE_COMPLETE, self.cluster.status)

    def test_refresh_does_not_write_back(self):
        stale = objects.Cluster.get_by_uuid(self.context, self.cluster.uuid)
        self._mark(self.cluster, 'UNFREEZING')
        stale.refresh()
        self.assertEqual('UNFREEZING', stale.freeze_status)
        self.cluster.freeze = None
        self.cluster.save()

        stale.status_reason = 'anything'
        stale.save()
        self.cluster.refresh()
        self.assertIsNone(self.cluster.freeze_status)
