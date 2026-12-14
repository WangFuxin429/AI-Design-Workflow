# Security

The 0.1 line is the current review target. No support SLA is offered.
Use trusted local copies in a private directory. The CLI runs locally; an AI
host or CI service may handle files differently. Never paste private reports
into a public issue. Names, paths, measurements and errors can be sensitive.

Images are limited to 32 million pixels per still. PPTX inspection rejects
archives above 5,000 entries or 100,000,000 declared uncompressed bytes.
These checks are not a sandbox. Do not process unknown archives or run against
shared writable paths. Verify exports visually; stripping metadata does not
remove sensitive content in pixels, filenames or visible text.

The image exporter uses exclusive creation. It can remove a newly created
partial output if encoding fails. Use a fresh destination under your control;
do not replace paths or change symlinks during processing. Shell redirections
like `> report.json` are handled by the shell and can overwrite files before
the program starts. Never redirect a report onto an input or an existing file.

For a suspected vulnerability, use the repository Security tab's private
report option if enabled. Otherwise ask for a private channel via a public
issue with **no vulnerability details**. Send only version, environment,
impact and a minimal synthetic reproducer in private. Do not send credentials
or client originals. Maintainers should reproduce privately, check affected
versions and coordinate a fix before disclosure.
