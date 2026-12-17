.. -*- rst -*-

================
 Manage Cluster
================

Lists, creates, shows details for, updates, and deletes Cluster.

Create new cluster
==================

.. rest_method:: POST /v1/clusters

Create new cluster based on cluster template.

Response Codes
--------------

.. rest_status_code:: success status.yaml

   - 202

.. rest_status_code:: error status.yaml

   - 400
   - 401
   - 403
   - 404

Request
-------

.. rest_parameters:: parameters.yaml

  - name: name
  - discovery_url: discovery_url
  - master_count: master_count
  - cluster_template_id: clustertemplate_id
  - node_count: node_count
  - create_timeout: create_timeout
  - keypair: keypair_id
  - master_flavor_id: master_flavor_id
  - labels: labels
  - merge_labels: merge_labels
  - docker_volume_size: docker_volume_size
  - flavor_id: flavor_id
  - fixed_subnet: fixed_subnet
  - fixed_network: fixed_network
  - floating_ip_enabled: floating_ip_enabled_cluster
  - master_lb_enabled: master_lb_enabled_cluster

.. note::

   Request for creating cluster is asynchronous from Newton.

Request Example
----------------

.. literalinclude:: samples/cluster-create-req.json
   :language: javascript

Response
--------

.. rest_parameters:: parameters.yaml

  - X-Openstack-Request-Id: request_id
  - uuid: cluster_id

Response Example
----------------

.. literalinclude:: samples/cluster-create-resp.json
   :language: javascript

List all clusters
=================

.. rest_method:: GET /v1/clusters

List all clusters in Magnum.

Response Codes
--------------

.. rest_status_code:: success status.yaml

   - 200

.. rest_status_code:: error status.yaml

   - 401
   - 403

Request
-------

.. rest_parameters:: parameters.yaml

  - limit: limit
  - marker: marker
  - sort_key: sort_key
  - sort_dir: sort_dir

Response
--------

.. rest_parameters:: parameters.yaml

  - X-Openstack-Request-Id: request_id
  - clusters: cluster_list
  - status: status
  - uuid: cluster_id
  - links: links
  - stack_id: stack_id
  - cluster_id: cluster_cluster_id
  - health_status: health_status
  - labels: labels
  - docker_volume_size: docker_volume_size
  - master_flavor_id: master_flavor_id
  - flavor_id: flavor_id
  - keypair: keypair_id
  - master_count: master_count
  - cluster_template_id: clustertemplate_id
  - node_count: node_count
  - create_timeout: create_timeout
  - name: name
  - frozen: frozen
  - freeze_status: freeze_status

Response Example
----------------

.. literalinclude:: samples/cluster-get-all-resp.json
   :language: javascript

List all clusters with details
==============================

.. rest_method:: GET /v1/clusters/detail

List all clusters in Magnum. Each one has the attributes that
``GET /v1/clusters/{cluster_ident}`` returns, except for ``faults``.

Response Codes
--------------

.. rest_status_code:: success status.yaml

   - 200

.. rest_status_code:: error status.yaml

   - 401
   - 403

Request
-------

.. rest_parameters:: parameters.yaml

  - limit: limit
  - marker: marker
  - sort_key: sort_key
  - sort_dir: sort_dir

Response
--------

.. rest_parameters:: parameters.yaml

  - X-Openstack-Request-Id: request_id
  - clusters: cluster_list

Show details of a cluster
=========================

.. rest_method:: GET /v1/clusters/{cluster_ident}

Get all information of a cluster in Magnum.

Response Codes
--------------

.. rest_status_code:: success status.yaml

   - 200

.. rest_status_code:: error status.yaml

   - 401
   - 403
   - 404

Request
-------

.. rest_parameters:: parameters.yaml

  - cluster_ident: cluster_ident

Response
--------

.. rest_parameters:: parameters.yaml

  - X-Openstack-Request-Id: request_id
  - status: status
  - uuid: cluster_id
  - links: links
  - stack_id: stack_id
  - created_at: created_at
  - api_address: api_address
  - discovery_url: discovery_url
  - updated_at: updated_at
  - master_count: master_count
  - coe_version: coe_version
  - keypair: keypair_id
  - cluster_template_id: clustertemplate_id
  - master_addresses: master_addresses
  - node_count: node_count
  - node_addresses: node_addresses
  - status_reason: status_reason
  - create_timeout: create_timeout
  - floating_ip_enabled: floating_ip_enabled_cluster
  - master_lb_enabled: master_lb_enabled_cluster
  - name: name
  - labels: labels
  - labels_overridden: labels_overridden
  - labels_added: labels_added
  - labels_skipped: labels_skipped
  - health_status: health_status
  - health_status_reason: health_status_reason
  - cluster_id: cluster_cluster_id
  - container_version: container_version
  - docker_volume_size: docker_volume_size
  - flavor_id: flavor_id
  - master_flavor_id: master_flavor_id
  - fixed_network: fixed_network
  - fixed_subnet: fixed_subnet
  - project_id: project_id_body
  - user_id: user_id
  - faults: faults
  - frozen: frozen
  - freeze_status: freeze_status
  - frozen_at: frozen_at
  - frozen_reason: frozen_reason

Response Example
----------------

.. literalinclude:: samples/cluster-get-one-resp.json
   :language: javascript

Delete a cluster
====================

.. rest_method:: DELETE /v1/clusters/{cluster_ident}

Delete a cluster.

Response Codes
--------------

.. rest_status_code:: success status.yaml

   - 204

.. rest_status_code:: error status.yaml

   - 401
   - 403
   - 404
   - 409

Request
-------

.. rest_parameters:: parameters.yaml

  - cluster_ident: cluster_ident

Response
--------

This request does not return anything in the response body.

.. rest_parameters:: parameters.yaml

  - X-Openstack-Request-Id: request_id

Update information of cluster
=============================

.. rest_method:: PATCH /v1/clusters/{cluster_ident}

Update information of one cluster attributes using operations
including: ``add``, ``replace`` or ``remove``. The attributes to ``add`` and
``replace`` in the form of ``key=value`` while ``remove`` only needs the keys.

Response Codes
--------------

.. rest_status_code:: success status.yaml

   - 202

.. rest_status_code:: error status.yaml

   - 400
   - 401
   - 403
   - 404
   - 409

Request
-------

.. rest_parameters:: parameters.yaml

  - cluster_ident: cluster_ident
  - path: path
  - value: value
  - op: op

.. note::

   Request for updating cluster is asynchronous from Newton.
   Currently only attribute ``node_count`` are supported for operation
   ``replace`` and ``remove``.

Request Example
----------------

.. literalinclude:: samples/cluster-update-req.json
   :language: javascript

Response
--------

.. rest_parameters:: parameters.yaml

  - X-Openstack-Request-Id: request_id
  - uuid: cluster_id

Response Example
----------------

.. literalinclude:: samples/cluster-create-resp.json
   :language: javascript


Resize a cluster
================

.. rest_method:: POST /v1/clusters/{cluster_ident}/actions/resize

Change the number of nodes of a node group, and optionally their flavor.

.. versionadded:: 1.7

Response Codes
--------------

.. rest_status_code:: success status.yaml

   - 202

.. rest_status_code:: error status.yaml

   - 400
   - 401
   - 403
   - 404
   - 409

Request
-------

.. rest_parameters:: parameters.yaml

  - cluster_ident: cluster_ident
  - node_count: node_count
  - nodes_to_remove: nodes_to_remove
  - nodegroup: nodegroup
  - flavor_id: resize_flavor_id

.. note::

   Without ``nodegroup``, the default worker node group is resized. The new
   number of nodes must be within the limits of the node group. Zero is
   possible since the microversion 1.10.

   With ``flavor_id``, the driver replaces all the nodes of the node group,
   one after the other. It may need quota for one more node during that time.

Request Example
----------------

.. literalinclude:: samples/cluster-resize-req.json
   :language: javascript

Response
--------

.. rest_parameters:: parameters.yaml

  - X-Openstack-Request-Id: request_id
  - uuid: cluster_id

Response Example
----------------

.. literalinclude:: samples/cluster-resize-resp.json
   :language: javascript


Upgrade a cluster
=================

.. rest_method:: POST /v1/clusters/{cluster_ident}/actions/upgrade

Upgrade a cluster to another cluster template.

.. versionadded:: 1.8

Response Codes
--------------

.. rest_status_code:: success status.yaml

   - 202

.. rest_status_code:: error status.yaml

   - 400
   - 401
   - 403
   - 404
   - 409

Request
-------

.. rest_parameters:: parameters.yaml

  - cluster_ident: cluster_ident
  - cluster_template: clustertemplate_id
  - max_batch_size: max_batch_size
  - nodegroup: nodegroup

.. note::

   Without ``nodegroup``, the default worker node group is upgraded. Node
   groups that were added to the cluster can only be upgraded to the cluster
   template that the cluster already has.

Request Example
----------------

.. literalinclude:: samples/cluster-upgrade-req.json
   :language: javascript

Response
--------

.. rest_parameters:: parameters.yaml

  - X-Openstack-Request-Id: request_id
  - uuid: cluster_id

Response Example
----------------

.. literalinclude:: samples/cluster-upgrade-resp.json
   :language: javascript

Freeze a cluster
================

.. rest_method:: POST /v1/clusters/{cluster_ident}/actions/freeze

Stop everything that a cluster runs, and keep all of its data. By default only
administrators can do this.

The request is asynchronous. ``freeze_status`` of the cluster is ``FREEZING``
until everything has stopped, and then ``FROZEN``. Meanwhile ``status`` is
``UPDATE_IN_PROGRESS`` and then ``UPDATE_COMPLETE``. Freezing a frozen cluster
changes nothing.

A frozen cluster can be read and deleted. Every other change of the cluster,
its node groups, its certificates or its credential is refused with the status
409, for administrators too.

The request itself fails with the status 409 if the cluster is being deleted,
or if its creation has only just begun.

.. versionadded:: 1.15

Response Codes
--------------

.. rest_status_code:: success status.yaml

   - 202

.. rest_status_code:: error status.yaml

   - 400
   - 401
   - 403
   - 404
   - 409

Request
-------

.. rest_parameters:: parameters.yaml

  - cluster_ident: cluster_ident
  - reason: freeze_reason

.. note::

   Without a reason, send ``{}`` as the body.

Request Example
----------------

.. literalinclude:: samples/cluster-freeze-req.json
   :language: javascript

Response
--------

.. rest_parameters:: parameters.yaml

  - X-Openstack-Request-Id: request_id
  - uuid: cluster_id

Response Example
----------------

.. literalinclude:: samples/cluster-freeze-resp.json
   :language: javascript

Unfreeze a cluster
==================

.. rest_method:: POST /v1/clusters/{cluster_ident}/actions/unfreeze

Start a frozen cluster again. By default only administrators can do this. A
freeze that isn't complete yet can be undone as well.

The request is asynchronous. ``freeze_status`` of the cluster is
``UNFREEZING`` until it works again, and then ``null``. Unfreezing a cluster
that isn't frozen changes nothing.

.. versionadded:: 1.15

Response Codes
--------------

.. rest_status_code:: success status.yaml

   - 202

.. rest_status_code:: error status.yaml

   - 400
   - 401
   - 403
   - 404
   - 409

Request
-------

.. rest_parameters:: parameters.yaml

  - cluster_ident: cluster_ident

.. note::

   The request has no body.

Response
--------

.. rest_parameters:: parameters.yaml

  - X-Openstack-Request-Id: request_id
  - uuid: cluster_id

Response Example
----------------

.. literalinclude:: samples/cluster-freeze-resp.json
   :language: javascript
