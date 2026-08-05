# Dynatrace query output contract

Use this exact compact response:

````markdown
Hipótesis inicial: ...

Query 1 — alcance amplio:
```dql
...
```

Query 2 — trace específico:
```dql
...
```

Qué mirar:
- ...

Siguiente corte:
- ...
````

When a trace ID is unavailable, keep `Query 2` as the next narrower service,
signature, or time-window cut. Never describe a draft query as executed or an
empty result as evidence unless the current integration actually returned it.
