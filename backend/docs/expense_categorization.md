# Expense Categorization Engine

FinanceFlow AI includes a reusable expense categorization engine for transaction
descriptions and uploaded bank-statement rows.

## Behavior

The engine runs in two stages:

1. Rule-based categorization checks known merchant and finance keywords.
2. AI fallback runs when no deterministic rule matches.

Every result returns:

- `category`: normalized expense category.
- `confidence`: float from `0.0` to `1.0`.
- `reasoning`: short explanation of why the category was selected.

## API

`POST /expense-categorization/categorize`

Authentication: Bearer token required.

Request:

```json
{
  "description": "POS-STARBUCKS-COFFEE",
  "amount": 525.0,
  "merchant_name": "Starbucks"
}
```

Response:

```json
{
  "category": "Food",
  "confidence": 0.95,
  "reasoning": "Matched food merchant keyword 'starbucks'."
}
```

## Reuse

Use `ExpenseCategorizationService.categorize(...)` from
`services.expense_categorization_service`.

The bank statement processing pipeline now uses the same service when assigning
transaction categories and confidence scores.
