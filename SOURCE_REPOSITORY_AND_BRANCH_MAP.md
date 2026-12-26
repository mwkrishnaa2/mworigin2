# Source Repository and Branch Map

## GitHub MWOrigin2

- Repository: https://github.com/mwkrishnaa2/mworigin2
- Default branch: `main`
- Integration branch: `integration/minuteway-unified`
- Integration HEAD at source handover: `e7b1e1b0b67c1a5ba10fff9c5ae20697e823f2f3`
- PR: https://github.com/mwkrishnaa2/mworigin2/pull/3
- Status: open, merge state CLEAN

## Bitbucket Reelio

- Repository: https://bitbucket.org/minuteway/minuteway-reelio.git
- Main: `97d2f5a75db397eb32a7b89dea12be8dd14dab3d` (known source value must be confirmed remotely)
- Feature branch: `feature/creator-brand-workspaces`
- Feature commit: `47fb294157a422ceca9e24cc410dec4bec6f95b5`

## Unified Bitbucket branch

- Branch: `feature/minuteway-unified-integration`
- Pushed commit: `e7b1e1b0b67c1a5ba10fff9c5ae20697e823f2f3`
- Remote verification: `git ls-remote` confirmed the branch SHA.

## Unified source rule

MWOrigin2 is the production foundation. Reelio remains the source for the Creator/Brand
workflow implementation and is preserved in the original repository. PR #3 will remain
reviewable on GitHub until merge authorization.
