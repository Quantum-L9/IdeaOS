# Deep Invariant Harvest Seam

IdeaOS owns *when a harvest is mandatory* and how harvested semantics are admitted. It does not own a second semantic-harvest implementation.

## Mandatory trigger policy v1
Run deep invariant harvest when any is true:
- `source_count >= 3`;
- historical versions are present;
- explicit supersession is present;
- naming transitions are present;
- ownership transitions are present;
- the idea materially evolved through conversation.

## External capability
Use the existing L9 intelligence-harvest capability. Preserve its laws:
- harvest meaning, not donor machinery;
- donor is evidence, not authority;
- stronger beneficiary semantics win;
- every admitted concept has evidence, destination, risks, portability closure, and an acceptance test;
- one disposition per concept;
- UNKNOWN remains UNKNOWN.

## IdeaOS admission output
Record:
- harvest status: `PASS | NOT_REQUIRED | BLOCKED`;
- trigger reasons;
- resolvable receipt reference;
- immutable receipt digest;
- harvested invariant IDs retained in `IdeaInvariantSet`.

A required harvest with no PASS receipt blocks Expansion Gate.
