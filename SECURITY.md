# Security

The scanner invokes Git locally without a shell, reads status metadata only, and does not run project commands. Use trusted Git installations and inspect untrusted repositories in an isolated environment. Agent instructions do not authorize executing arbitrary project code or deployment commands. File paths may contain sensitive data; redact before sharing reports.

For suspected vulnerabilities, use GitHub private vulnerability reporting if enabled. Otherwise open a minimal issue requesting a private contact channel without posting exploit details or sensitive information.
