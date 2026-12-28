import sys

import pytest

needs_permission_bits = pytest.mark.skipif(
    sys.platform == "win32", reason="Windows closes nothing to its owner by mode"
)
