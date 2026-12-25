# Mermaid that works

Checked against the documentation of [Mermaid](https://mermaid.js.org/intro/). GitHub and wikis often run an older version, so stay with old forms for them.

## Flow, with groups

```mermaid
flowchart LR
  buyer([Buyer]) -->|places order| shop[Shop]
  subgraph own [Our servers]
    shop -->|stores| db[(Orders)]
    shop -->|puts job| queue[/Queue/]
    queue -->|hands over| worker[Mailer]
  end
  worker -->|sends receipt| mail{{Mail service}}
```

## Sequence

```mermaid
sequenceDiagram
  actor B as Buyer
  participant S as Shop
  participant P as Payment service
  B->>S: presses Pay
  S->>P: asks for payment
  alt card accepted
    P-->>S: paid
    S-->>B: shows receipt
  else card refused
    P-->>S: refused, with reason
    S-->>B: asks for another card
  end
```

## Data

```mermaid
erDiagram
  CUSTOMER ||--o{ ORDER : places
  ORDER ||--|{ LINE : contains
  ORDER {
    uuid id PK
    uuid customer_id FK
    timestamp paid_at
  }
```

## States

```mermaid
stateDiagram-v2
  [*] --> Open
  Open --> Paid : payment arrives
  Open --> Cancelled : 24 hours pass
  Paid --> Refunded : refund agreed
```

## Traps

| Trap | Way out |
| --- | --- |
| Brackets, quotes or `#` in a label break it | Quotes around it: `a["Check (twice)"]`; `#quot;` for quotes |
| `end` as a word in small letters | `End`, or in quotes |
| `o` or `x` right after `---` makes a circle or cross | A space: `A --- oven` |
| Labels run wide | `<br/>` in the middle |
| Lines cross | Change the order in which boxes appear; turn `LR` into `TB` |
| Own colours unreadable in dark mode | None, or set fill, line and text together with `classDef` |
| Too many boxes | Two diagrams |
| `click` and HTML do nothing on GitHub | They are switched off there |
