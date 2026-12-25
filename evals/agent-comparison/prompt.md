Answer 20 questions about a small company's data. Work alone, and use only what is described here.

MATERIAL

The questions are in `questions.txt`. Each one says which data it is about: `services` or `products`.

Write your answers to `answers.json` in the same folder, as one object with the question number as the key:

    {"1": {"status": "answered", "answer": ["..."]}, "2": {"status": "not_in_data", "answer": []}}

- `answer` is always a list. For services, give the `id`. For products, give the `sku`. For anything else, give the value as the data writes it.
- Use `not_in_data` when the data cannot answer the question, or when the question names something the data does not contain.

When the file is written, reply with only the word "done".
