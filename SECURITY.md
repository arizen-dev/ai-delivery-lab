# Safe use and private reports

For a sensitive defect, use **Security → Report a vulnerability** on GitHub. If that option is unavailable, ask for a private channel without disclosing the defect. Use invented data in a reproduction. Support is best effort.

## Running the lab

The code review exercises start Python subprocesses on the supplied examples. They provide no sandbox. Inspect changes before running them. Never put untrusted patches, credentials or production settings in the exercises.

Keep local exports outside version control. Replace names with stable aliases, including team names, which appear in release output. Test reports can contain paths.

The checks rely on the supplied policies, membership records, test results and clock. Protect those inputs independently. Verify current permission at deployment, even when the offline check passes.
