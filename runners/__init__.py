"""Executables: one runner per registered gate, scan or probe.

``kairos`` is the library and is imported; ``runners`` is executed. Run any runner from the
repository root as a module, so that ``kairos`` resolves without installing anything::

    python -m runners.gatem --pages 21

Every runner is importable without side effects; work happens only under ``__main__``.

**Imports between runners stay inside a gate family.** ``gatem2`` builds on Gate 3's measured
``RETENTION``, ``gate4`` prices Gate D's pairs, and ``replicate`` re-runs Gate 1's baselines; the
import records which gate a result depends on. Anything used across families belongs in ``kairos``.

``docs/README.md`` maps each runner to its registration and its results document. Documents dated
before this package existed name runners by their old root-level path (``gatem.py``); the file
names are unchanged.
"""
