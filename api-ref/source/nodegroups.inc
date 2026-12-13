.. -*- rst -*-

====================
 Manage Node Groups
====================

Lists, creates, shows details for, updates, and deletes the node groups of a
cluster. All nodes of a node group have the same configuration. Every cluster
has one for its masters and one for its workers from the start.

To change the number of nodes, resize the cluster with the ``nodegroup``.

.. versionadded:: 1.9

Create a node group
===================

.. rest_method:: POST /v1/clusters/{cluster_ident}/nodegroups

Add a node group to a cluster. The request is asynchronous.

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
  - name: nodegroup_name
  - role: nodegroup_role
  - node_count: nodegroup_node_count
  - min_node_count: min_node_count
  - max_node_count: max_node_count
  - flavor_id: nodegroup_flavor_id
  - image_id: nodegroup_image_id
  - docker_volume_size: docker_volume_size
  - labels: labels
  - merge_labels: merge_labels
  - node_labels: node_labels
  - node_taints: node_taints

Request Example
---------------

.. literalinclude:: samples/nodegroup-create-req.json
   :language: javascript

Response
--------

.. rest_parameters:: parameters.yaml

  - X-Openstack-Request-Id: request_id
  - uuid: nodegroup_uuid
  - name: nodegroup_name
  - role: nodegroup_role
  - is_default: is_default
  - node_count: nodegroup_node_count
  - flavor_id: nodegroup_flavor_id
  - image_id: nodegroup_image_id
  - status: nodegroup_status
  - stack_id: stack_id
  - cluster_id: nodegroup_cluster_id
  - project_id: project_id_body
  - min_node_count: min_node_count
  - max_node_count: max_node_count
  - node_addresses: node_addresses
  - docker_volume_size: docker_volume_size
  - labels: labels
  - labels_overridden: labels_overridden
  - labels_added: labels_added
  - labels_skipped: labels_skipped
  - node_labels: node_labels
  - node_taints: node_taints
  - status_reason: nodegroup_status_reason
  - version: version
  - links: links
  - created_at: created_at
  - updated_at: updated_at

Response Example
----------------

.. literalinclude:: samples/nodegroup-create-resp.json
   :language: javascript

List all node groups
====================

.. rest_method:: GET /v1/clusters/{cluster_ident}/nodegroups

List all node groups of a cluster.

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
  - role: role_query
  - limit: limit
  - marker: marker
  - sort_key: sort_key
  - sort_dir: sort_dir

Response
--------

.. rest_parameters:: parameters.yaml

  - X-Openstack-Request-Id: request_id
  - nodegroups: nodegroup_list
  - uuid: nodegroup_uuid
  - name: nodegroup_name
  - role: nodegroup_role
  - is_default: is_default
  - node_count: nodegroup_node_count
  - flavor_id: nodegroup_flavor_id
  - image_id: nodegroup_image_id
  - status: nodegroup_status
  - stack_id: stack_id

Response Example
----------------

.. literalinclude:: samples/nodegroup-get-all-resp.json
   :language: javascript

Show details of a node group
============================

.. rest_method:: GET /v1/clusters/{cluster_ident}/nodegroups/{nodegroup_ident}

Get all information of a node group.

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
  - nodegroup_ident: nodegroup_ident

Response
--------

.. rest_parameters:: parameters.yaml

  - X-Openstack-Request-Id: request_id
  - uuid: nodegroup_uuid
  - name: nodegroup_name
  - role: nodegroup_role
  - is_default: is_default
  - node_count: nodegroup_node_count
  - flavor_id: nodegroup_flavor_id
  - image_id: nodegroup_image_id
  - status: nodegroup_status
  - stack_id: stack_id
  - cluster_id: nodegroup_cluster_id
  - project_id: project_id_body
  - min_node_count: min_node_count
  - max_node_count: max_node_count
  - node_addresses: node_addresses
  - docker_volume_size: docker_volume_size
  - labels: labels
  - labels_overridden: labels_overridden
  - labels_added: labels_added
  - labels_skipped: labels_skipped
  - node_labels: node_labels
  - node_taints: node_taints
  - status_reason: nodegroup_status_reason
  - version: version
  - links: links
  - created_at: created_at
  - updated_at: updated_at

Response Example
----------------

.. literalinclude:: samples/nodegroup-get-one-resp.json
   :language: javascript

Update a node group
===================

.. rest_method:: PATCH /v1/clusters/{cluster_ident}/nodegroups/{nodegroup_ident}

Change ``min_node_count``, ``max_node_count``, ``node_labels`` or
``node_taints`` of a node group. Other attributes can not be changed. The
request is asynchronous.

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
  - nodegroup_ident: nodegroup_ident
  - path: path
  - value: value
  - op: op

Request Example
---------------

.. literalinclude:: samples/nodegroup-update-req.json
   :language: javascript

Response
--------

.. rest_parameters:: parameters.yaml

  - X-Openstack-Request-Id: request_id
  - uuid: nodegroup_uuid
  - name: nodegroup_name
  - role: nodegroup_role
  - is_default: is_default
  - node_count: nodegroup_node_count
  - flavor_id: nodegroup_flavor_id
  - image_id: nodegroup_image_id
  - status: nodegroup_status
  - stack_id: stack_id
  - cluster_id: nodegroup_cluster_id
  - project_id: project_id_body
  - min_node_count: min_node_count
  - max_node_count: max_node_count
  - node_addresses: node_addresses
  - docker_volume_size: docker_volume_size
  - labels: labels
  - labels_overridden: labels_overridden
  - labels_added: labels_added
  - labels_skipped: labels_skipped
  - node_labels: node_labels
  - node_taints: node_taints
  - status_reason: nodegroup_status_reason
  - version: version
  - links: links
  - created_at: created_at
  - updated_at: updated_at

Delete a node group
===================

.. rest_method:: DELETE /v1/clusters/{cluster_ident}/nodegroups/{nodegroup_ident}

Delete a node group and its nodes. The request is asynchronous. The node
groups that were created together with the cluster can not be deleted.

Response Codes
--------------

.. rest_status_code:: success status.yaml

   - 204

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
  - nodegroup_ident: nodegroup_ident

Response
--------

This request does not return anything in the response body.

.. rest_parameters:: parameters.yaml

  - X-Openstack-Request-Id: request_id
