.. -*- rst -*-

============================
 Manage Cluster Credentials
============================

Rotate the credential of a cluster
==================================

.. rest_method:: PATCH /v1/credentials/{cluster_ident}

Replace the credential that the cluster uses to access the cloud. The request
has no body.

.. versionadded:: 1.12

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

Response
--------

.. rest_parameters:: parameters.yaml

  - X-Openstack-Request-Id: request_id
  - uuid: cluster_id
