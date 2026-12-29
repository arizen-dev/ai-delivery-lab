# Safe use and private reports

The CLI reads local files. Keep them outside version control and use aliases. Team names appear in release output. Treat the results as review evidence. Enforce live permissions separately at deployment.

The examples assume trusted policies, membership records, test results and a clock. They are educational exercises. Keep them separate from real authorization, CI and deployment systems.

The code review launches Python subprocesses on the included synthetic snippets. It does not sandbox untrusted code. Review any changes before running them. Never paste third-party patches, private records, access tokens or production settings into the exercises.

Use GitHub’s **Security → Report a vulnerability** on this repository for sensitive defects. If that option is unavailable, withhold details and request a private reporting channel. Include only synthetic reproductions. Support is best effort.
