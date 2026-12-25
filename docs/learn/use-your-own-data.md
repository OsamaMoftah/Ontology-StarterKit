# Use your own data

`ontokit init` turns a CSV into a pack you can test and serve. Each row becomes one record.

```bash
ontokit init catalog --csv services.csv --class Service --key id --link owner=Team
```

| Option | Meaning | Default |
| --- | --- | --- |
| `--csv` | The file to read: UTF-8, separated by commas, semicolons or tabs | A small fictional table |
| `--class` | What one row describes | The file name |
| `--key` | A column with a different value in every row | `id`, or the first column |
| `--link COLUMN=Class` | Turn a column into a link to another kind of thing. Repeat it for more links | None |
| `--namespace` | The base address of your terms, ending in `/` or `#` | `https://example.org/<pack>/` |

Link a column to the row's own class for relations such as a person's manager. Every value must then match the key of another row.

Set `--namespace` to an address you control before you share a pack.

## Review the draft

The command reads your rows and drafts the rest. Check these three things:

1. **Required fields.** A column with no gaps becomes required in `shapes.ttl`. Remove `sh:minCount 1` if a gap would be acceptable.
2. **Types.** Whole numbers, decimals, dates written as `2026-01-31` and `true`/`false` get a type. Anything mixed, or with leading zeros, stays text.
3. **Expected answers.** Files in `expected/` record what the data says today. They are right only if your data is.

## Add a question

1. Write the query in `queries/my-question.rq`.
2. Add it to `questions.yaml` with the question in plain words.
3. List it under `queries` and `expected` in `manifest.yaml`.
4. Write the answer you expect in `expected/my-question.json`, then run `ontokit test catalog`.

Write the expected answer by hand when you can. If you changed the data on purpose, `ontokit test catalog --update` accepts the new answers; read the diff before you commit it.

## Connect an agent

Install the `mcp` extra, then point your client at `ontokit serve`. Use full paths, because clients often start in another directory.

For Claude Code:

```bash
claude mcp add catalog -- /full/path/.venv/bin/ontokit serve /full/path/catalog
```

For Claude Desktop, Cursor and other clients that use a JSON configuration:

```json
{
  "mcpServers": {
    "catalog": {
      "command": "/full/path/.venv/bin/ontokit",
      "args": ["serve", "/full/path/catalog"]
    }
  }
}
```

Point it at a directory to serve every pack inside. The agent gets three tools: `list_packs`, `query` and `validate`. It cannot write data or run its own queries. The server has no sign-in, so keep it on your machine.

## Try, break, explain

Delete a `name` from `services.csv`, create the pack again under another name, and compare the two `shapes.ttl` files. The column is no longer required, and a `missing-name` question appears. The kit describes the data it was given; only you can say whether the gap is allowed.
