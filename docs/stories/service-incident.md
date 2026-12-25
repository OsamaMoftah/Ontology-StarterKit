# The paragraph that agreed with everyone

*A made-up story, for workshops. It isn't medical, legal or investment advice.*

A client wanted to know whether a drug candidate was ready to discuss with a regulator. The consultants had three sources: a slide that cited an older paper, a report that named the condition differently, and an internal note with no source at all.

They gave all three to an AI model. It wrote a clear, confident paragraph that sounded like the sources agreed. They didn't.

A junior analyst noticed, because she tried to find the sentence that supported the second line and couldn't.

So the team took the paragraph apart. Each claim became a record, with a link to its evidence, and each piece of evidence had a link to its source. Then they asked a plain question: which claims have nothing behind them?

One did. It was the claim the client cared about most.

They didn't delete it. They marked it unsupported, gave it to a named person, and told the client. The report was shorter than planned, and the client could see which parts to lean on.

## What to take from it

- Fluent text hides disagreement. Records with sources show it.
- "We don't know yet" is a finding. Report it, with a name next to it.
- The software found the gap. Deciding what it meant took someone who knows the field.

Try the question yourself in the [evidence room example](../../examples/consulting-evidence-room/README.md): `ontokit query consulting-evidence-room unsupported`. It has different claims from the story, and three of them have nothing behind them. The example also records who reviewed each claim, and when.
