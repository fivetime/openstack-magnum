#    Licensed under the Apache License, Version 2.0 (the "License");
#    you may not use this file except in compliance with the License.
#    You may obtain a copy of the License at
#
#        http://www.apache.org/licenses/LICENSE-2.0
#
#    Unless required by applicable law or agreed to in writing, software
#    distributed under the License is distributed on an "AS IS" BASIS,
#    WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
#    See the License for the specific language governing permissions and
#    limitations under the License.

import pecan
import wsme
from wsme import types as wtypes

from magnum.api import attr_validator
from magnum.api.controllers import base
from magnum.api.controllers.v1 import types
from magnum.api import expose
from magnum.api import utils as api_utils
from magnum.api import validation
from magnum.common import clients
from magnum.common import exception
from magnum.common import policy
import magnum.conf
from magnum.drivers.common.driver import Driver
from magnum import objects

CONF = magnum.conf.CONF


class ClusterID(wtypes.Base):
    """API representation of a cluster ID

    This class enforces type checking and value constraints, and converts
    between the internal object model and the API representation of a cluster
    ID.
    """

    uuid = types.uuid
    """Unique UUID for this cluster"""

    def __init__(self, uuid):
        self.uuid = uuid


class ClusterResizeRequest(base.APIBase):
    """API object for handling resize requests.

    This class enforces type checking and value constraints.
    """

    node_count = wsme.wsattr(wtypes.IntegerType(minimum=0), mandatory=True)
    """The expected node count after resize."""

    nodes_to_remove = wsme.wsattr([wtypes.text], mandatory=False,
                                  default=[])
    """Instance ID list for nodes to be removed."""

    nodegroup = wtypes.StringType(min_length=1, max_length=255)
    """Group of nodes to be uprgaded (master or node)"""

    flavor_id = wtypes.StringType(min_length=1, max_length=255)
    """New flavor of the nodes, which replaces all of them"""


class ClusterUpgradeRequest(base.APIBase):
    """API object for handling upgrade requests.

    This class enforces type checking and value constraints.
    """

    max_batch_size = wtypes.IntegerType(minimum=1)
    """Max batch size of nodes to be upraded in parallel"""

    nodegroup = wtypes.StringType(min_length=1, max_length=255)
    """Group of nodes to be uprgaded (master or node)"""

    cluster_template = wtypes.StringType(min_length=1, max_length=255)
    """The cluster_template UUID"""


class ClusterFreezeRequest(base.APIBase):
    """API object for handling freeze requests.

    This class enforces type checking and value constraints.
    """

    reason = wtypes.StringType(max_length=255)
    """Why the cluster is frozen, for the owner of the cluster to read"""


class ActionsController(base.Controller):
    """REST controller for cluster actions."""
    def __init__(self):
        super(ActionsController, self).__init__()

    _custom_actions = {
        'resize': ['POST'],
        'upgrade': ['POST'],
        'freeze': ['POST'],
        'unfreeze': ['POST'],
    }

    @base.Controller.api_version("1.7", "1.9")
    @expose.expose(ClusterID, types.uuid_or_name,
                   body=ClusterResizeRequest, status_code=202)
    def resize(self, cluster_ident, cluster_resize_req):
        if cluster_resize_req.node_count == 0:
            raise exception.ZeroNodeCountNotSupported()
        return self._resize(cluster_ident, cluster_resize_req)

    @base.Controller.api_version("1.10")  # noqa
    @expose.expose(ClusterID, types.uuid_or_name,
                   body=ClusterResizeRequest, status_code=202)
    def resize(self, cluster_ident, cluster_resize_req):  # noqa
        return self._resize(cluster_ident, cluster_resize_req)

    def _resize(self, cluster_ident, cluster_resize_req):
        """Resize a cluster.

        :param cluster_ident: UUID of a cluster or logical name of the cluster.
        """
        context = pecan.request.context
        cluster = api_utils.get_resource('Cluster', cluster_ident)
        policy.enforce(context, 'cluster:resize', cluster,
                       action='cluster:resize')
        api_utils.ensure_not_frozen(cluster)

        if (cluster_resize_req.nodegroup == wtypes.Unset or
                not cluster_resize_req.nodegroup):
            # NOTE(ttsiouts): If the nodegroup is not specified
            # reflect the change to the default worker nodegroup
            nodegroup = cluster.default_ng_worker
        else:
            nodegroup = objects.NodeGroup.get(
                context, cluster.uuid, cluster_resize_req.nodegroup)

        # NOTE(ttsiouts): Make sure that the new node count is within
        # the configured boundaries of the selected nodegroup.
        if (nodegroup.role != "master" and
           nodegroup.min_node_count > cluster_resize_req.node_count):
            raise exception.NGResizeOutBounds(
                nodegroup=nodegroup.name, min_nc=nodegroup.min_node_count,
                max_nc=nodegroup.max_node_count)
        if (nodegroup.role != "master" and nodegroup.max_node_count and
                nodegroup.max_node_count < cluster_resize_req.node_count):
            raise exception.NGResizeOutBounds(
                nodegroup=nodegroup.name, min_nc=nodegroup.min_node_count,
                max_nc=nodegroup.max_node_count)

        if nodegroup.role == "master":
            cluster_driver = Driver.get_driver_for_cluster(context, cluster)
            cluster_driver.validate_master_resize(
                cluster_resize_req.node_count)

        kwargs = {}
        if cluster_resize_req.flavor_id:
            self._validate_new_flavor(
                context, cluster, nodegroup, cluster_resize_req)
            # NOTE: A conductor of an older release does not know this
            # argument, so only send it if it is needed.
            kwargs['flavor_id'] = cluster_resize_req.flavor_id

        pecan.request.rpcapi.cluster_resize_async(
            cluster,
            cluster_resize_req.node_count,
            cluster_resize_req.nodes_to_remove,
            nodegroup,
            **kwargs)
        return ClusterID(cluster.uuid)

    @staticmethod
    def _validate_new_flavor(context, cluster, nodegroup, cluster_resize_req):
        if pecan.request.version.minor < 16:
            raise exception.NodeGroupFlavorNotAcceptable()

        flavor_id = cluster_resize_req.flavor_id
        boot_volume_size = (nodegroup.labels or {}).get(
            'boot_volume_size', (cluster.labels or {}).get(
                'boot_volume_size', CONF.cinder.default_boot_volume_size))
        cli = clients.OpenStackClients(context)
        attr_validator.validate_flavor(cli, flavor_id)
        attr_validator.validate_flavor_root_volume_size(
            cli, flavor_id, boot_volume_size)

        cluster_driver = Driver.get_driver_for_cluster(context, cluster)
        cluster_driver.validate_nodegroup_flavor(
            context, cluster.obj_clone(), nodegroup.obj_clone(),
            flavor_id, cluster_resize_req.node_count)

    @base.Controller.api_version("1.7", "1.7")
    @expose.expose(ClusterID, types.uuid_or_name,
                   body=ClusterUpgradeRequest, status_code=202)
    def upgrade(self, cluster_ident, cluster_upgrade_req):
        raise exception.ClusterUpgradeNotSupported()

    @base.Controller.api_version("1.8")  # noqa
    @expose.expose(ClusterID, types.uuid_or_name,
                   body=ClusterUpgradeRequest, status_code=202)
    def upgrade(self, cluster_ident, cluster_upgrade_req):  # noqa
        return self._upgrade(cluster_ident, cluster_upgrade_req)

    def _upgrade(self, cluster_ident, cluster_upgrade_req):
        """Upgrade a cluster.

        :param cluster_ident: UUID of a cluster or logical name of the cluster.
        """
        context = pecan.request.context
        if context.is_admin:
            policy.enforce(context, "cluster:upgrade_all_projects",
                           action="cluster:upgrade_all_projects")
            context.all_tenants = True

        cluster = api_utils.get_resource('Cluster', cluster_ident)
        policy.enforce(context, 'cluster:upgrade', cluster,
                       action='cluster:upgrade')
        api_utils.ensure_not_frozen(cluster)

        new_cluster_template = api_utils.get_resource(
            'ClusterTemplate', cluster_upgrade_req.cluster_template)

        if (cluster_upgrade_req.nodegroup == wtypes.Unset or
                not cluster_upgrade_req.nodegroup):
            # NOTE(ttsiouts): If the nodegroup is not specified
            # reflect the change to the default worker nodegroup
            nodegroup = cluster.default_ng_worker
        else:
            nodegroup = objects.NodeGroup.get(
                context, cluster.uuid, cluster_upgrade_req.nodegroup)
            if (new_cluster_template.uuid != cluster.cluster_template_id
                    and not nodegroup.is_default):
                reason = ("Nodegroup %s can be upgraded only to "
                          "match cluster's template (%s).")
                reason = reason % (nodegroup.name,
                                   cluster.cluster_template.name)
                raise exception.InvalidClusterTemplateForUpgrade(reason=reason)

        max_batch_size = (
            None if cluster_upgrade_req.max_batch_size == wtypes.Unset
            else cluster_upgrade_req.max_batch_size
        )

        cluster_driver = validation.get_driver_for_cluster(
            context, cluster, ignore_missing=True)
        if cluster_driver is not None:
            cluster_driver.validate_cluster_upgrade(
                context, cluster.obj_clone(), new_cluster_template.obj_clone(),
                max_batch_size, nodegroup.obj_clone())

        pecan.request.rpcapi.cluster_upgrade(
            cluster,
            new_cluster_template,
            max_batch_size,
            nodegroup)
        return ClusterID(cluster.uuid)

    # NOTE: To find the method of any action, pecan reads all of them, which
    # fails for one that has nothing for the requested version.
    @base.Controller.api_version("1.7", "1.14")
    @expose.expose(ClusterID, types.uuid_or_name,
                   body=ClusterFreezeRequest, status_code=202)
    def freeze(self, cluster_ident, cluster_freeze_req):
        raise exception.ClusterFreezeNotSupported()

    @base.Controller.api_version("1.15")  # noqa
    @expose.expose(ClusterID, types.uuid_or_name,
                   body=ClusterFreezeRequest, status_code=202)
    def freeze(self, cluster_ident, cluster_freeze_req):  # noqa
        """Stop everything that a cluster runs, and keep all of its data.

        :param cluster_ident: UUID of a cluster or logical name of the cluster.
        """
        cluster = self._get_cluster_as_admin(cluster_ident, 'cluster:freeze')
        pecan.request.rpcapi.cluster_freeze(
            cluster.uuid, reason=cluster_freeze_req.reason or None)
        return ClusterID(cluster.uuid)

    @base.Controller.api_version("1.7", "1.14")
    @expose.expose(ClusterID, types.uuid_or_name, status_code=202)
    def unfreeze(self, cluster_ident):
        raise exception.ClusterFreezeNotSupported()

    @base.Controller.api_version("1.15")  # noqa
    @expose.expose(ClusterID, types.uuid_or_name, status_code=202)
    def unfreeze(self, cluster_ident):  # noqa
        """Start a frozen cluster again.

        :param cluster_ident: UUID of a cluster or logical name of the cluster.
        """
        cluster = self._get_cluster_as_admin(cluster_ident, 'cluster:unfreeze')
        pecan.request.rpcapi.cluster_unfreeze(cluster.uuid)
        return ClusterID(cluster.uuid)

    @staticmethod
    def _get_cluster_as_admin(cluster_ident, action):
        context = pecan.request.context
        policy.enforce(context, action, action=action)
        context.all_tenants = True
        return api_utils.get_resource('Cluster', cluster_ident)
