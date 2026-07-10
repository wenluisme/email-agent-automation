# API Contract

The open-source template ships with a local JSON data source. Production users can implement their own API adapter behind the `CustomerSource` protocol.

## CustomerSource Protocol

```python
class CustomerSource(Protocol):
    def fetch_customers(self) -> list[Customer]:
        ...
```

## Privacy Guidance

Keep private API details outside this repository:

- API domains
- Header names
- Secret formats
- Authentication tokens
- Raw response samples copied from production

Use sanitized fixtures when documenting integrations.
