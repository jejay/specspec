---
id: przmxmo=
type: implementation
parents:
- 1ev9uZo=
- Q7FDb7A=
- bAxm6Zk=
sources:
- path: package.json
- path: package-lock.json
- path: pyproject.toml
- path: tools/release.py
- path: tools/build_icon.py
- path: vscode/scripts/package.cjs
- path: vscode/README.md
- path: vscode/test-host/install.cjs
- path: vscode/test-host/run.cjs
- path: vscode/test-host/smoke.cjs
- path: vscode/test/install.test.cjs
- path: electron/scripts/package.cjs
- path: electron/test/package.test.cjs
- path: electron/test-host/run.cjs
- path: graph-ui-common/scripts/build.cjs
- path: graph-ui-common/test/build.test.cjs
- path: src/specspec/model.py
- path: tests/test_release.py
- path: tests/test_cli_literal_layout.py
- path: tests/test_repository_docs.py
- path: README.md
- path: CONTRIBUTING.md
- path: CHANGELOG.md
- path: branding/identity.sha256.json
- path: branding/specspec-logo-light.svg
- path: branding/specspec-logo-dark.svg
- path: branding/specspec-logo-light.png
- path: branding/specspec-logo-dark.png
- path: branding/specspec-logo-tagline-light.png
- path: branding/specspec-logo-tagline-dark.png
- path: branding/app-icon.ico
- path: .github/workflows/ci.yml
- path: .github/workflows/release-build.yml
---
# Build and qualify independent local CLI and visual-host artifacts

The root private npm workspace/lock and scripts install, build and test the shared
renderer, VS Code and Electron adapters. Python metadata builds an isolated global
CLI wheel/source distribution containing the initialization template. Local VSIX
creation packages compiled adapter/common code, assets and dependency notices;
Electron packaging allowlists runtime files, supplies the selected native launcher
and creates a current-platform portable archive. The standard-library release
inspector checks versions, resources, runtime membership, asset/license presence
and archive semantics, then writes artifact digests and a manifest.

README.md opens with the tagline lockup and the why-to-how pictogram in one row, a headline, small editor screenshots and a table of contents, says in How specspec works what using specspec changes in a project, gives a quick start, then explains both spectra with figures and screenshots in terms of the product and its artifacts, with the planning app as one example;
the editor guide in vscode/README.md, CONTRIBUTING.md and CHANGELOG.md cover editor
use, development and releases, and release notes.
The original supplied artwork and local experiments are preserved. The two tagline lockups are the final light/dark logo SVGs with the tagline drawn by the brand builder's outlined-text helper at its lockup position, viewed at the artwork with blank space above, to the right and beneath, and rendered by resvg at 2x; identity.sha256.json records their digests and how they were made.

Fresh isolated uv-tool installs from both wheel and source distribution exercise
Unicode, physical EOL replacement, raw versus logical readings, generated instructions
and preserved owner bytes outside the checkout. Artifact-host probes install the
VSIX in a disposable extensions directory with a separate test controller, and run
the unpacked desktop executable against the isolated global-style CLI. Complete canvas, native-document, source, consent, invalid-graph, watcher, Git,
spotlight and reload suites have their assertions and production safeguards.
 Manual artifact builds upload without publication, owner installs or Git writes; a pushed version tag also attaches the editor packages to the GitHub release of that tag. Public CLI publication has its own explicitly authorized release workflow.

Permission-sensitive Linux archive verification executes on a POSIX filesystem.
Qualification records distinguish the executed Python/archive environment from
unexecuted graphical hosts.
