# SPDX-License-Identifier: Apache-2.0
"""Regression tests for the pyki manylinux wheel-build staging.

``sync_to_cf.sh --manylinux`` stages only the pyki subtree into ``/work``.
``setup.py`` links ``../../third_party/profiler`` and the native
``profiler-link.h`` symlink resolves five levels up; from ``/work`` both
land on ``/third_party/profiler``, which the script must bind-mount from
the shared ``src/third_party/profiler`` tree. Without that mount the
container build cannot find libprofiler.a, link.ld, or profiler.h.
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PYKI = ROOT / "agent/collection_framework/src/plugins/pyki"
SCRIPT = PYKI / "sync_to_cf.sh"
SHARED_PROFILER = ROOT / "agent/collection_framework/src/third_party/profiler"


def test_manylinux_mounts_shared_profiler_tree():
    text = SCRIPT.read_text()
    assert re.search(
        r'-v\s+"\$SCRIPT_DIR/\.\./\.\./third_party/profiler"'
        r":/third_party/profiler",
        text,
    ), "the container run must bind-mount the shared profiler tree at /third_party/profiler"


def test_mount_source_path_exists():
    # The mount expression is relative to the script directory (the pyki
    # plugin root); two levels up is collection_framework/src.
    assert (PYKI / "../../third_party/profiler").resolve() == SHARED_PROFILER.resolve()
    assert (SHARED_PROFILER / "src/libprofiler.a").is_file()
    assert (SHARED_PROFILER / "include/profiler.h").is_file()
    assert (SHARED_PROFILER / "link.ld").is_file()
