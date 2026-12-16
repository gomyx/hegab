# hegab design notes

These design notes explain why hegab keeps its comment trail report sorted, small and free of runtime dependencies.

Covers comment trail for TOML files. Out of scope: everything else.

- Reproducible output, ordered findings.
- Offline, no packages beyond the standard library.
- A table cannot be defined twice, even with the same keys, so this case is handled explicitly.
