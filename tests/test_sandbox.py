"""Sandbox self-checks. They run only inside the CI container (EXPECT_SANDBOX=1)
and prove the sandbox really is isolated: no network, read-only source, no secrets.
"""

import errno
import os
import socket
from pathlib import Path

import pytest

pytestmark = pytest.mark.skipif(
    os.environ.get("EXPECT_SANDBOX") != "1", reason="runs only inside the CI sandbox container"
)


def test_network_is_blocked():
    with pytest.raises(OSError):
        socket.create_connection(("1.1.1.1", 443), timeout=3)


def test_source_tree_is_read_only():
    work = Path("/work")
    assert work.is_dir(), "source mount is missing, so this check would prove nothing"
    with pytest.raises(OSError) as excinfo:
        (work / "write_probe.txt").write_text("x")
    assert excinfo.value.errno in (errno.EROFS, errno.EACCES)


def test_no_secrets_in_environment():
    words = ("TOKEN", "SECRET", "PASSWORD", "API_KEY")
    leaked = [name for name in os.environ if any(w in name.upper() for w in words)]
    assert leaked == []
