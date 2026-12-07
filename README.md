# openDKR

openDKR is a proposed, filesystem-native way to connect product requirements to test evidence for the code under review. A reviewer should be able to see what a feature promises, which tests check it, and whether those tests ran for the proposed change.

Start with the [first-release product requirements](PRD.md#start-with-one-feature). The [CSV import example](PRD.md#a-change-from-start-to-finish) shows why a green CI badge alone cannot tell you whether an oversized import saves zero rows. The [pilot](PRD.md#how-to-evaluate-the-pilot) defines how to test the reporting approach.

This pull request is a product proposal, not an installable release. The proposed first slice is one feature, existing tests, and a revision-bound review report. No specific agent, test runner, or development workflow is required.
