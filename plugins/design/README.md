# Design

Design offers six independent skills. Choose `design-experience` for a user journey, `design-interface` for a particular screen, and `review-design` for critique of a render. Use `design-system` for installed shared contracts, `information-design` for a report or chart, and `accessibility-review` for criterion-based testing.

For an isolated local trial, build the Design marketplace with `python scripts/build_codex_package.py --plugin design --output dist/design-trial` from the repository root. Select Design from the generated Codex marketplace in a trial installation. Portable clients can load the plugin under `dist/design-trial/portable/plugins/design`. Invoke a skill explicitly, for example `$design:review-design`, or use a matching task description. Each skill loads its own references as needed. No role setup, service connection, brand installation or dependency on another plugin is required.

Keep app guidance, selected profiles and product-specific exceptions in the consuming project. Use local evaluation fixtures to exercise the skills before using them on a real rendered product. A local build verifies package contents; a registry release and client installation require their own receipts.
