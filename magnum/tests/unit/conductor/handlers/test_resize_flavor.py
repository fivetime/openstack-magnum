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

from magnum.conductor.handlers import cluster_conductor
from magnum import objects
from magnum.objects import fields
from magnum.tests import fake_notifier
from magnum.tests.unit.db import base as db_base
from magnum.tests.unit.objects import utils as obj_utils

STATUS = fields.ClusterStatus


class TestResizeFlavor(db_base.DbTestCase):

    def setUp(self):
        super(TestResizeFlavor, self).setUp()
        self.handler = cluster_conductor.Handler()
        self.cluster = obj_utils.create_test_cluster(
            self.context, status=STATUS.CREATE_COMPLETE,
            master_flavor_id='small', flavor_id='worker')
        self.driver = mock.MagicMock()
        p = mock.patch('magnum.drivers.common.driver.Driver.get_driver',
                       return_value=self.driver)
        p.start()
        self.addCleanup(p.stop)
        p = mock.patch('magnum.conductor.scale_manager.get_scale_manager')
        p.start()
        self.addCleanup(p.stop)
        self.addCleanup(fake_notifier.reset)
        master = self.cluster.default_ng_master
        master.flavor_id = 'small'
        master.save()

    def _resize(self, nodegroup, **kwargs):
        self.handler.cluster_resize(
            self.context, self.cluster, 3, [], nodegroup, **kwargs)

    def _flavors(self):
        cluster = objects.Cluster.get_by_uuid(self.context, self.cluster.uuid)
        return (cluster.master_flavor_id, cluster.flavor_id,
                cluster.default_ng_master.flavor_id)

    def test_master(self):
        self._resize(self.cluster.default_ng_master, flavor_id='large')

        call = self.driver.resize_cluster.call_args
        self.assertEqual({'flavor_id': 'large'}, call.kwargs)
        self.assertEqual(('large', 'worker', 'large'), self._flavors())

    def test_default_worker(self):
        self._resize(self.cluster.default_ng_worker, flavor_id='large')

        self.assertEqual(('small', 'large', 'small'), self._flavors())

    def test_without_flavor(self):
        self._resize(self.cluster.default_ng_master)

        # Other drivers don't know the argument.
        self.assertEqual({}, self.driver.resize_cluster.call_args.kwargs)
        self.assertEqual(('small', 'worker', 'small'), self._flavors())

    def test_failure(self):
        self.driver.resize_cluster.side_effect = ValueError('no')

        self.assertRaises(ValueError, self._resize,
                          self.cluster.default_ng_master, flavor_id='large')

        self.assertEqual(('small', 'worker', 'small'), self._flavors())
