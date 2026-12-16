# Appointments reviewed-endpoint exception

Date: 1 October 2026  
Status: Adopted for the bounded appointments pilot only.  
Reviewer codename: P.

The conversation user approved the [reviewed-endpoint contract](../09-appointments-interlocks/review/Reviewed_endpoint_contract.DRAFT.2026-10-01.md) and designated P as reviewer. The [acceptance record](../09-appointments-interlocks/review/endpoint-policy-acceptance.2026-10-01.json) records the instruction and its limits. The original draft and baseline identity workflow remain unchanged so their historical locks remain valid.

All eight safeguards in that contract are adopted. The exception applies only to the 36 eligible rows under research plan `aplan-d754af1a940b52ee9bcb50cf4e7db265`: 33 people, five distinct bodies, 36 appointment events and 36 MEMBER_OF relationships. Explicit reviewed mappings to immutable canonical IDs may establish these endpoints without permanent external identifiers. No automatic name/profile matching, parent-body merger, scope expansion or release of the six held rows is authorized. Other batches retain the external-identifier endpoint rule.

P is a reviewer codename, not an assertion that P has already reviewed or signed a particular artifact. When the user specifically delegates P's research or review work to the assistant, the artifact must say **agent-assisted review for P** and identify the actual preparation method. Such work must never be presented as an independent human signoff. Human approval and its actual authorization source remain separately recorded; neither role assignment nor policy approval supplies approval of a future exact manifest.

The approved next work is implementation/testing and successor-manifest preparation. A named exact-manifest approval, fresh drift checks and separate exact-hash application confirmation are still required. Receipt-schema changes are disclosed in the successor manifest and are not applied during preparation. MCP, HTTP and site deployment remain paused.
