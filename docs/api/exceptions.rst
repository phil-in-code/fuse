Exceptions
==========

Fuse raises an exception before sending a request that breaks a documented Braze rule. Every
exception is a subclass of :class:`~fuse.core.errors.FuseError`.

.. autoexception:: fuse.core.errors.FuseError

.. autoexception:: fuse.core.errors.BrazeClientError

.. automodule:: fuse.endpoints.handlers.exceptions
   :members:
   :show-inheritance:
