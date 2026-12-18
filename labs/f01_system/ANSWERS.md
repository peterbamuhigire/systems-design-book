# F1 answer key

Chain: app, network, mobile-money service, ledger, notification. Run
`python -m labs.f01_system.transfer`.

| Part switched off | What the sender sees | Money moved? |
|---|---|---|
| app | app_will_not_open | no |
| network | request_timed_out | no |
| mobile_money_service | service_unavailable | no |
| ledger | payment_refused_no_money_moved | no |
| notification | paid_but_no_receipt | yes (the sender must check the balance) |

A failure before the ledger moves nothing. A failure after it moves money and
hides the proof: this is why the receipt is a separate, retryable step.
