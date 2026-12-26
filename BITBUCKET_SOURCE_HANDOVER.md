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
- Previously reported pushed commit: `a0ce2ed8a577d9387bcbbeb7bc66867ce57e9954`
- Independent remote `git ls-remote` verification: BLOCKED because credentials are unavailable.
- Bitbucket PR form:
  https://bitbucket.org/minuteway/minuteway-reelio/pull-requests/new?source=feature/minuteway-unified-integration&t=1

Credentials must never be committed or pasted into logs. Push using Bitbucket's existing
VS Code/terminal credential mechanism or a secure prompt.
