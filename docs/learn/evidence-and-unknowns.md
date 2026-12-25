# Evidence and unknown answers

"Who owns Reports?" has a tempting wrong answer: nobody. The table doesn't say that. It says nothing, and an agent that reports a gap as a fact will sooner or later mislead someone.

## Ask about the gap

```bash
ontokit query catalog record-details --input id=reports --evidence
```

```json
{
  "pack": "catalog",
  "version": "0.1.0",
  "query": "record-details",
  "inputs": {
    "id": "reports"
  },
  "rows": [
    {
      "id": "reports",
      "name": "Reports",
      "launched": "2026-01-20"
    }
  ],
  "evidence": [
...
  ],
  "notes": [],
...
}
```

There's no owner in the row. The kit leaves the field out, and doesn't fill it with "none" or an empty string. `evidence` lists the statements in your data that produced the row, so you can check them.

## Three kinds of nothing

They look alike and mean different things:

![Three empty answers. A gap: we know Reports, but not its owner. A wrong name: Team Auroa isn't in the data. No match: nothing launched before 2020.](../../media/site/three-kinds-of-nothing.svg)

| You ask | You get | It means |
| --- | --- | --- |
| Who owns Reports? | A row without an owner | We know the service. Its owner isn't recorded. |
| What does Team Auroa own? | No rows, and a note | That name isn't in the data. Check the spelling. |
| Which services launched before 2020? | No rows | Nothing in the data matches |

Try the misspelled one:

```bash
ontokit query catalog with-owner --input owner="Team Auroa" --evidence
```

```json
{
...
  "rows": [],
  "evidence": [],
  "notes": [
    "The data does not contain owner 'Team Auroa'. Check the spelling before you treat this as an answer."
  ],
...
}
```

An agent connected to the pack gets these notes too, and is asked to pass them on.

## What evidence can't tell you

Evidence shows what the data says. It doesn't show that the data is right. If the CSV names the wrong team, you'll get the wrong team, with evidence.

It also can't show you something that isn't there. Ask `missing-owner`, and the kit cites the record it found, then adds a note that no statement can prove a gap.

Specialists call this the open-world assumption: what isn't stated is unknown, not false. Most databases assume the opposite, which is fine for a payroll and risky for an org chart that nobody has updated since spring.

Next: [use your own data](use-your-own-data.md).
