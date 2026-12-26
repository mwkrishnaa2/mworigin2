# Bitbucket Source Handover

Repository: https://bitbucket.org/minuteway/minuteway-reelio.git

Preserve:
- `main`
- `feature/creator-brand-workspaces`
- Other existing branches

The unified source should be added on a dedicated Bitbucket branch, for example
`feature/minuteway-unified-integration`, without overwriting `main` or Reelio feature work.
The branch must contain the MWOrigin2 source plus the integrated Reelio additions.

Credentials must never be committed or pasted into logs. Push using Bitbucket's existing
VS Code/terminal credential mechanism or a secure prompt.
