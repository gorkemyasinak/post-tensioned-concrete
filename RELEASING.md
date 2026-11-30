# Releasing ptconcrete

Releases are automatic. To publish version X.Y.Z:

1. Set `version = "X.Y.Z"` in `pyproject.toml` and `__version__ = "X.Y.Z"` in
   `src/ptconcrete/__init__.py` (a test checks that they agree).
2. Add a `## vX.Y.Z - <date> - <short title>` section at the top of `CHANGELOG.md`
   (a test checks that it exists; it becomes the release notes).
3. Push to `main`.

The *test-and-build-desktop* workflow then runs the tests and the verification suite, builds the
Windows and macOS desktop applications and - because tag `vX.Y.Z` does not exist yet - creates the
tag and the GitHub release with the notes and both zip files attached. Versions `0.x` are marked as
pre-releases. A push that does not change the version publishes nothing.

Optional approval gate: in the repository *Settings → Environments → release*, add yourself as a
required reviewer. Each release then waits for one *Approve* click (also possible from the GitHub
mobile app) before it is published.

A release can also be published by hand on the GitHub *Releases* page; the workflow then builds
the zips and attaches them to that release.
