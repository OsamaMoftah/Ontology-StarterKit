# Use your own data

Bring a CSV where each row is one thing: a product, a supplier, a contract, a sample. Ten rows are enough to start. If your data is confidential, note that the kit runs on your machine and sends nothing anywhere, but an agent you connect will see whatever its questions return.

Here is a table with some of the mess real ones have:

<!-- write -->
```csv title="products.csv"
sku;product;supplier;unit price;in stock
00417;Desk lamp;Nordlys;39.90;true
00418;Floor lamp;Nordlys;89.00;false
00502;Notebook;;4.50;true
```

```bash
ontokit init products --csv products.csv --class Product --key sku --link supplier=Supplier
```

```text
Created products with 5 questions: all-records, record-details, by-supplier, with-supplier, missing-supplier
...
```

Semicolons are fine. The article number `00417` keeps its zeros, because the kit treats numbers with leading zeros as text. And you can ask about one product:

```bash
ontokit query products record-details --input sku=00417
```

```json
[
  {
    "sku": "00417",
    "product": "Desk lamp",
    "supplier_Supplier": "Nordlys",
    "unitPrice": "39.90",
    "inStock": "true"
  }
]
```

## Options

- **`--csv`** is the file to read, in UTF-8, with commas, semicolons or tabs. Leave it out and you get a small made-up table.
- **`--class`** says what one row describes. Leave it out and the kit uses the file name.
- **`--key`** is the column that identifies a row, with a different value in each. Leave it out and the kit takes `id`, or the first column.
- **`--link COLUMN=Class`** turns a column into a link to another kind of thing. Repeat it for more. Other columns stay plain values.
- **`--namespace`** is the start of every identifier, ending in `/` or `#`. Leave it out and you get `https://example.org/<pack>/`.

You can link a column to the row's own class, for example a person's manager. Each value then has to match the key of another row.

Before you share a pack, set `--namespace` to an address you control.

## Read the draft before you trust it

The kit guesses from your rows. Check three guesses:

1. **What is required.** A column without gaps becomes required in `shapes.ttl`. If a gap would be fine, delete `sh:minCount 1`.
2. **What type it is.** Whole numbers, decimals, `true`/`false` and dates like `2026-01-31` get a type. A column with a mixture stays text.
3. **What the answers are.** The files in `expected/` record what your data says today, mistakes included.

## Add questions

[Lesson 3](competency-questions.md) shows how to write one. A question can also ask for a value. Use a variable in the query, and declare an input with the same name in `questions.yaml`:

```yaml
- id: with-supplier
  question: Which Product records have a given supplier (Supplier)?
  query: queries/with-supplier.rq
  inputs:
    supplier:
      type: string
      description: The supplier to look for
      example: Nordlys
```

`example` is required, because `ontokit test` runs the question with it. `type` can be `string`, `integer`, `decimal`, `boolean`, `date` or `iri`.

Values have to match the data exactly, capital letters included. Text with a language tag, such as `"Lampe"@de`, doesn't match. Input is passed as a value and never becomes part of the query, so nobody can slip a query into it.

## Connect an agent

Point your agent at `ontokit serve`. Use full paths, since most clients start in another folder.

To find the full path of `ontokit`, run `which ontokit` on macOS and Linux, or `where.exe ontokit` on Windows.

Claude Code:

<!-- skip -->
```bash
claude mcp add products -- /full/path/.venv/bin/ontokit serve /full/path/products
```

Claude Desktop, Cursor and others that use a JSON file:

```json title="your client's MCP settings"
{
  "mcpServers": {
    "products": {
      "command": "/full/path/.venv/bin/ontokit",
      "args": ["serve", "/full/path/products"]
    }
  }
}
```

On Windows, the path ends in `.venv\Scripts\ontokit.exe`. In a JSON file, write each backslash twice: `"C:\\Users\\you\\work\\.venv\\Scripts\\ontokit.exe"`.

Then ask: "Which products have no supplier?" To offer several packs at once, give the folder that holds them.

The agent can list the questions, ask them, and check the data against the rules. It can't change data or write its own queries. The server has no sign-in, so keep it on your own machine.

## What the agent gets back

| Field | What it holds |
| --- | --- |
| `rows` | The answer |
| `evidence` | For each row, the statements that produced it |
| `notes` | Anything the evidence can't show, or a value that isn't in your data |
| `sources` | What you wrote in `sources.yaml`, for the pack as a whole |

Counts, nested queries and path patterns such as `ex:next+` come with a note, because their evidence is incomplete. If the evidence would make a reply too big, the kit leaves it out and says so.

## Where it stops

The kit suits small, reviewed data: a few thousand rows, one CSV per pack. It has no live connection to your systems, so rebuild the pack when the data changes. For more than that, the files are open standards that graph databases can read.
