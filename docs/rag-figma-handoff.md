# Document assistant design handoff

Verified 2026-11-26 in [Figma — screens and states](https://www.figma.com/design/O301uymGXWDrYe3VYRM6Rk/Dashboard?node-id=73-169). Subsequently implemented at Next.js `/documents`, including the user's replacement logo exported from the updated header. Native controls replace the library's `primitives` examples because that package is not installed in this project.

- Initial screen `73:171`: no document or question selected; submit disabled; no fabricated result.
- Answer screen `73:207`: explicit selected property, question, answer, exact filename/page and visible evidence excerpt. Example uses the fictional Versailles two-bedroom fact.
- Loading `73:250`: clear progress message and disabled action; prevent duplicate submissions.
- Missing information `73:259`: explicit abstention and reformulation action; do not confuse a 200 abstention with a service outage.
- Service error `73:268`: preserve question/document; retry the same request.
- Invalid question `73:277`: explain the required non-whitespace question; focus the field when correcting it.
- All states use editable Inter text, auto layout and reusable components. Desktop frames are 900 px wide. A dedicated mobile mockup and clickable prototype are not part of this addition.
- North Star `1:2` and existing simulator remain untouched. Board `73:169` is a design deliverable, not evidence of frontend implementation.

## Implemented Next.js behavior

- Use the four exact filenames from the [API contract](rag-api-contract.md); present readable property names.
- Clear previous answers when document or question changes; do not display stale evidence.
- Render up to three returned passages with filenames and one-based page numbers; do not label them automatically verified citations.
- Keep the fictional-data notice visible. No upload, multi-document chat or PDF-opening action is promised by the design.
- Use associated form labels, keyboard-accessible native selection, visible focus, status announcements and alert text for errors.
- Stack content responsively; long filenames must wrap on narrow screens.

The 20-question API evaluation, final milestone documentation, English Notion notes and two-minute recording remain pending.
