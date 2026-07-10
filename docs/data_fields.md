# Data Fields

The framework expects generic customer lifecycle fields. Rename or adapt your internal fields before passing data into the campaign runner.

| Field | Type | Description |
| --- | --- | --- |
| `uid` | string | Internal customer identifier. Use fake IDs in examples. |
| `email` | string | Customer email address. |
| `username` | string | Display name or account name. |
| `owner_id` | string | Account manager identifier. |
| `source` | string | Lifecycle source, such as `signup`, `trial`, or `paid_user`. |
| `has_unpaid_order` | boolean | Whether the customer started checkout but did not pay. |
| `trial_state` | string | Trial state, such as `active`, `interrupted`, or `expiring`. |
| `consume_rate` | number | Resource usage percentage. |
| `package_name` | string | Product or package display name. |
| `business_scope` | string | General use-case category. |

Do not expose raw internal schemas in a public repository.
