# Bitbucket Source Handover

Repository: https://bitbucket.org/minuteway/minuteway-reelio.git

Preserve:
- `main`
- `feature/creator-brand-workspaces`
- Other existing branches

The unified source should be added on a dedicated Bitbucket branch, for example
`feature/minuteway-unified-integration`, without overwriting `main` or Reelio feature work.
The branch must contain the MWOrigin2 source plus the integrated Reelio additions.

Verified pushed branch:

- `feature/minuteway-unified-integration`
- Commit: `10b8181133c6c7ef976e50cf44ea98dc477d3810`
- Remote `git ls-remote` verification passed.
- Bitbucket PR form:
  https://bitbucket.org/minuteway/minuteway-reelio/pull-requests/new?source=feature/minuteway-unified-integration&t=1

Credentials must never be committed or pasted into logs. Push using Bitbucket's existing
VS Code/terminal credential mechanism or a secure prompt.
