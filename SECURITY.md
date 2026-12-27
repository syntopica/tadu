# Security policy

## Supported versions

Security fixes go to the latest release. While 1.x is current, that is the latest 1.x version;
older ones get no separate fixes, so upgrade first.

## Report a vulnerability

Use GitHub's private form: [report a
vulnerability](https://github.com/syntopica/tadu/security/advisories/new). Please do not open a
public issue or discussion.

Say which version (`tadu --version`), what an attacker can do, and the steps or files that show it.
Use invented data, never a real backlog or token. You will get an answer in the report, and credit
in the advisory if you want it.

## What counts

tadu reads files that other people can write, and `tadu board` can serve a team, so these matter
most:

- a backlog, workspace or fact file that makes tadu run a program or write outside the repository;
- a board that shows a person a repository they cannot read, or lets them change one they may not;
- a token, session or private text that ends up in a log, a page or a commit.

The guide of the [team board](docs/team-board.md) says what its sign-in protects and what it does
not.
