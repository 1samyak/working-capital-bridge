# Working capital bridge

A receivables balance that increased by 40 does not necessarily consume 40 in cash: part of the increase might have arrived through FX or an acquisition. Give the bridge those non-cash balance movements explicitly so that the remainder can be tested against the reported working-capital cash effect.

```sh
python working_capital_bridge.py example.json
```

The bundled example produces this reconciliation (all values synthetic):

| Account | Gross balance change | Non-cash change | Cash effect |
| --- | ---: | ---: | ---: |
| Receivables | 40 | 10 | -30 |
| Payables | 40 | 5 | 35 |
| Total cash effect | | | 5 |

The reported figure is 5, giving residual zero and `reconciled: true`.

## Sign convention

Copy [example.json](example.json). Opening and closing balances are positive magnitudes; classify each account as an operating asset or liability. Supply non-cash balance change with its actual sign. The remaining balance movement is negated for assets but not for liabilities. The tool reports the reconciliation residual against a configurable tolerance, not a verdict about the business.

Use a consistent currency and scale, and choose only the accounts included in the matching cash-flow line. It does not derive financing, tax, reclassification or acquisition movements automatically, nor replace a full operating cash-flow reconciliation. See [IAS 7](https://www.ifrs.org/issued-standards/list-of-standards/ias-7-statement-of-cash-flows/) for background.

Python 3.10+ (standard library). Decimal amounts are emitted as JSON strings. `python -m unittest -v` runs the tests. MIT.
