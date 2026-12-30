# Task for the model

Read each record in the supplied JSON array. Each record describes an independent invoice. Return exactly one JSON object per line for each case, with no code fences or explanation. Include only `id`, `status` and `balance`.

Use these rules for this exercise.

1. Keep the input ID. Express the signed balance in **integer hundredths of a Kenyan shilling**.
2. Subtract approved credit notes from the invoice total. Subtract confirmed payments, then add back any refunds. A fully reversed payment contributes zero. Ignore pending payments.
3. Count a repeated receipt ID only once when the details agree. Distinct IDs are distinct payments, even when the amounts match.
4. A positive balance means `open`, zero means `paid` and a negative balance means `credit`.
5. If the invoice total is missing or the same receipt ID has conflicting amounts, return `review` and a JSON `null` balance.

For example, a KES 10.00 invoice with KES 9.50 confirmed would produce this line.

```json
{"id":"example","status":"open","balance":50}
```
