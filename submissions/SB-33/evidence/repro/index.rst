SB-33 autodoc empty __all__ reproduction
========================================

Empty list
----------

.. automodule:: empty_list
   :members:

Empty tuple
-----------

.. automodule:: empty_tuple
   :members:

No __all__
----------

.. automodule:: no_all
   :members:

Non-empty __all__
-----------------

.. automodule:: some_all
   :members:
   :member-order: bysource

Empty list ignored module all
-----------------------------

.. automodule:: empty_list
   :members:
   :ignore-module-all:

Empty list explicit members
---------------------------

.. automodule:: empty_list
   :members: foo

Invalid __all__ string
----------------------

.. automodule:: bad_all
   :members:

Invalid __all__ element
-----------------------

.. automodule:: bad_all_elem
   :members:
