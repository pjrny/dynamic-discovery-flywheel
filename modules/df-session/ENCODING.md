# Controller JSON interchange v1

[Node 24](canonical.mjs) and [CPython 3.11+](canonical.py) provide the same three
functions using only their standard libraries. The controller uses a restricted
RFC 8785 JSON Canonicalization Scheme profile.

| Call | Behavior |
| --- | --- |
| `canonical(value)` | Produce the unique compact JSON text for a supported value. |
| `parse(text)` | Return a decoded value only when its canonical text equals the input exactly. |
| `sha(value)` | Return lowercase hexadecimal SHA-256 over the UTF-8 bytes of `canonical(value)`. |

For example, `canonical({"2":1,"10":0})` returns `{"10":0,"2":1}`.
To check a wire digest, use `sha(parse(text))`. Calling `sha(text)` hashes a JSON
string containing the text. A digest verifies integrity against a trusted anchor.
Authorization, signatures and replay controls belong to the surrounding protocol.

## Wire rules

- Decode bytes as strict UTF-8. Reject a byte order mark before decoding and
  preserve whitespace. Give the original text directly to `parse`. A permissive
  parser can silently discard duplicate keys or round an input number before the
  canonical check sees it. If using newline-framed records, remove only the agreed
  framing delimiter outside the parser.
- Sort object keys by unsigned UTF-16 code units, recursively. Preserve array order
  and Unicode code points without normalization. Reject lone surrogates. Escape
  quotes, backslashes and ASCII control characters using ECMAScript JSON rules.
- Use plain objects with string keys or Python dictionaries, dense arrays or Python
  lists, strings, booleans, null and supported numbers. The maximum nesting is 128
  containers. Cycles, implicit conversions, getters, symbol keys, sparse arrays,
  Python tuples and arbitrary classes are outside the profile. Bound payload sizes
  before parsing and use ordinary data objects.
- The parser checks exact text equality after decoding and re-encoding. This rejects
  duplicate keys, alternate escapes, extra whitespace, reordered keys, noncanonical
  numbers and lossy decimal spellings, including nested occurrences. It accepts
  `0` and rejects the spelling `-0`. Encoding a numeric negative zero produces `0`.

## Precision

The controller accepts finite IEEE 754 binary64 values. Every integral value must
be within **−9,007,199,254,740,991 through 9,007,199,254,740,991**, inclusive.
That restriction also applies to integral floats and exponent forms. Carry larger
identifiers, exact monetary decimals and arbitrary-precision quantities as
schema-defined strings. Neither runtime can recover precision already lost before
a number reached the encoder.

Node formats numbers with native `JSON.stringify`. Python uses the shortest
round-tripping binary64 significand and applies the ECMAScript display rules.
For a nonzero magnitude from `1e-6` inclusive to `1e21` exclusive the representation
uses ordinary decimal notation. Outside that interval it uses lowercase `e`, a
signed exponent and no redundant leading zeros.

Both modules expose an explicit `binary64` namespace with the same functions for
interoperability checks that need the wider RFC number range, such as `1e+30`.
It permits finite integral doubles outside the controller interval. Python accepts
a large integer argument in this mode only if it converts to a double exactly.
The wide parser treats JSON numbers as binary64. Keep controller records on the
default profile. Never retry a failed strict parse in wide mode.

## Reproduce

Set `DDF_PYTHON` to your CPython executable. From this directory run

~~~sh
node --test test-canonical.mjs
~~~

[Tests](test-canonical.mjs) compare independent encodings of the same synthetic
double bit patterns, including neighbors of notation boundaries. They also check
UTF-16 ordering, UTF-8 digests, escaping, malformed inputs and unsafe values.
The Python subprocess runs in isolated mode without site packages or bytecode
writes. The suite is a compatibility test, with no claim of exhaustive conformance.
