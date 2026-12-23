# SPDX-License-Identifier: Apache-2.0
"""Regression tests for the vendored pyki profiler header link.

``pyki.cpp`` includes ``"profiler-link.h"`` from ``src/pyki/native/``, and
``setup.py`` compiles that directory by glob. The link must resolve to the
shared libprofiler header under ``src/third_party/profiler/``; while it was
dangling, the ``sync_to_cf.sh`` wheel rebuild path was silently broken.
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
NATIVE = ROOT / "agent/collection_framework/src/plugins/pyki/src/pyki/native"
LINK = NATIVE / "profiler-link.h"
SHARED_HEADER = (
    ROOT / "agent/collection_framework/src/third_party/profiler/include/profiler.h"
)


def test_profiler_link_resolves_to_shared_header():
    assert LINK.is_symlink(), "profiler-link.h should stay a symlink"
    assert SHARED_HEADER.is_file(), "shared libprofiler header must exist"
    assert LINK.resolve() == SHARED_HEADER.resolve(), (
        f"profiler-link.h resolves to {LINK.resolve()}, "
        f"expected the shared header {SHARED_HEADER}"
    )


def test_pyki_cpp_still_includes_the_link():
    # Pins the premise of the link test: if the include ever disappears,
    # the link (and this test) should be revisited together.
    assert '#include "profiler-link.h"' in (NATIVE / "pyki.cpp").read_text()
