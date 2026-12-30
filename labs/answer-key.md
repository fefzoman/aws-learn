# Worked incident answers · open after predicting

Run from the repository root with Python 3.10+. For each row, run
`python3 labs/capstone.py NUMBER --verify --restore FIELD` with the listed
field (repeat the option for 07). Each repaired run must show
`delivery_gate: true`, Get through the key boundary, and a different-prefix
Get denied specifically at the object boundary. No files or credentials
are created. Predictions should precede the modeled probe.

| Ticket | Two supporting observations | Alternative to falsify | Smallest fixture repair |
|---|---|---|---|
| 01 | No session returned; caller is default/worker rather than inventory/writer. | S3 prefix denial requires a signed request that never happened. | Restore `caller`: correct the workload association, not trust for the default account. |
| 02 | Cached session exists; observation time 900 equals expiration 900. | Missing trust would block issuance, not leave a previously issued session. | Restore `now` for the fresh-relative-clock scenario; in a service refresh the credential. |
| 03 | No HTTP response; endpoint table picks blackhole /24 over local /16 on return. | Endpoint 403 needs an HTTP exchange; forward route alone does not prove TCP. | Restore `return_routes`, preserving the broad local route. |
| 04 | TLS connects; Get is absent from the endpoint’s allow-list even though the role allows the prefix. | A different role grant does not alter the endpoint gate. The missing audit event alone decides nothing. | Restore `endpoint_actions` for the approved Get path. |
| 05 | Put landed under orders; reader requests customers, outside its literal grant. | Key policy is not reached; widening KMS would not fix Get. | Restore `object_key` to the intended pointer; do not expand access. |
| 06 | Publisher Put succeeded; reader’s request passes object authorization but key access lacks Decrypt. | GenerateDataKey success says nothing about a different caller and operation. | Restore `key_access` only for the reader on inventory-key. |
| 07 | Initial connection times out with a /24 return blackhole; after restoring the return path, the exact same reader reaches the key check and fails. | A route-only diagnosis cannot predict a working read after transport is restored. | First restore `return_routes` and run `--probe`; then restore `key_access` too and run `--verify`. |

For 07 the expected progression is transport denial → key denial →
independent delivery pass with unrelated prefix still denied. If the follow-up
read uses a different object, principal or schedule, it is not an independent
verification of the original result.
