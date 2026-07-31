# Release topology

Apply this sequence independently in every repository:

1. Confirm the functional commit set and exclusions from current evidence.
2. Create the repository's metadata-only release commit after all functional
   commits.
3. Create the annotated release tag on that release commit.
4. When the repository release flow requires integration to `main`, create the
   later merge with `--no-ff` and without squash.
5. Keep the release tag on the release commit; never move it to the later merge
   commit.

Each repository owns its own semantic version. A multi-repository release may
use different versions and tags; derive each one from that repository's
current metadata, history, and declared release manifest.

For every repository prove:

```text
functional commits -> metadata-only release commit -> annotated tag
                                               \
                                                -> optional later --no-ff merge to main
```

The release/tag MR must have squash disabled. Enable squash only when an
explicit Jira Release rule or repository policy requires it and the resulting
topology still preserves the annotated tag on the metadata-only release
commit.
