# Release Process

How to cut a release.

## Pre-release Checklist

- All CI workflows pass on `main`.
- Dependency audit is green or temporary ignores are documented.
- Changelog is updated with concise, scoped release notes.
- README and setup commands are validated end-to-end.

## Versioning

Use semantic versioning as defined in `CHANGELOG.md`.

- `MAJOR` for breaking repository or semantic behavior changes.
- `MINOR` for backward-compatible feature additions.
- `PATCH` for backward-compatible fixes and hardening.

## Release Notes Content

Each release should include:

- Key behavior changes
- Security and hardening updates
- Workflow/CI changes
- Ontology impact notes (if applicable)

## Publishing a release

After the checklist passes, update `CHANGELOG.md`, commit the release version,
and create an annotated tag:

```bash
git tag -a v0.3.0 -m "Ontology StarterKit 0.3.0"
git push origin main --follow-tags
```

The tag workflow rebuilds the package, uploads the source and wheel as an
artifact, and creates a GitHub Release.

## Publishing to PyPI

PyPI trusts this repository's `publish.yml` workflow, so there is no password or
token to store. Set it up once, on both [PyPI](https://pypi.org/manage/account/publishing/)
and [TestPyPI](https://test.pypi.org/manage/account/publishing/). They have
separate accounts. Add a pending publisher with these values:

| Field | PyPI | TestPyPI |
|---|---|---|
| Project name | `ontology-starterkit` | `ontology-starterkit` |
| Owner | `OsamaMoftah` | `OsamaMoftah` |
| Repository | `Ontology-StarterKit` | `Ontology-StarterKit` |
| Workflow | `publish.yml` | `publish.yml` |
| Environment | `pypi` | `testpypi` |

In GitHub, open Settings, then Environments, and create `pypi`. Add yourself as
a required reviewer and allow only tags that match `v*`. Do this before you add
the publisher on PyPI. The workflow checks that a tag is on `main`, but anyone
who can push a tag could change the workflow in it. Your approval is what stops
that.

Then, for each release:

1. In GitHub, open Actions, choose "Publish to PyPI", pick the version tag and
   run it with `testpypi`.
2. Install the test release in a new environment and run `ontokit test hello-ontology`.
3. Run the workflow again with `pypi`.

PyPI never lets you reuse a version number, even after you delete the release.
The workflow refuses a tag that doesn't match the version in `pyproject.toml`.
