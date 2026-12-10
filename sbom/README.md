# Source SBOM

`cyclonedx.json` is a CycloneDX 1.6 source inventory. The checked-in exercises use the Python standard library; the repository does not specify a Python version or a third-party dependency lockfile. The Python component therefore has no version, and its properties list statically imported standard-library modules.

Update it after changing imports with `python3 scripts/sbom.py write` and commit the result. `python3 scripts/sbom.py check` compares the generated inventory and rejects unknown absolute imports or newly tracked dependency manifests, so dependency support must be added before merging such changes. The check uses Python 3.10 or newer and reads tracked Python files from Git.

Static import analysis does not identify dynamic imports, executables, downloaded files, installed packages, or a particular runtime environment. It is not a resolved dependency graph or a build-artifact inventory.
