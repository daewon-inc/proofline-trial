# Review guidance

The JSON responses built in `orders/api.py` are a public contract: `orders/client.py` ships to partners and
reads their fields.

```proofline-rule
{"key":"public-response-fields","text":"Flag public response fields removed while a supported client still reads them. Cite the removed field and the client read, and say what the client does once the field is gone.","path_globs":["/orders/api.py"]}
```
