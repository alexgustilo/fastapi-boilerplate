# Architecture

## Feature-based structure
Every feature lives in its own folder: `app/features/<name>/`. Adding a feature means adding
one folder. Removing a feature means deleting one folder. Nothing else needs editing.

## Layers inside a feature
~~~
router.py        HTTP only: receive the request, call the service, return a schema
schemas.py       Pydantic request/response models
service.py       business logic (talks to the repository, never to HTTP)
repository.py    data access (in-memory here; the place where a database goes)
dependencies.py  the feature's Depends(...) wiring
exceptions.py    the feature's errors (subclasses of AppError)
~~~

Dependency direction: `router -> service -> repository`. Never the other way around.

| Layer      | Allowed                                  | Not allowed                          |
|------------|------------------------------------------|--------------------------------------|
| router     | call a service, return a schema          | business rules, data access          |
| service    | logic, raising AppError, calling repo    | `Request`/`Response`, HTTP status    |
| repository | read/write data                          | business rules, raising HTTP errors  |

Repository and service methods are `async` on purpose, so swapping the in-memory store for a
real database does not change any signature.

## Cross-feature rule (important)
A feature's public surface is its `service`, `schemas`, `dependencies`, and `exceptions`.
**Never** import another feature's `repository`. If you need another feature's data, call its
service. Without this rule a feature-based layout turns into spaghetti around 15 features.

## Errors
Raise a subclass of `AppError` from the service. The global handler builds the response:
~~~json
{"error": {"code": "item_not_found", "message": "Item not found", "details": null}}
~~~
Do not `raise HTTPException` inside features.

## Auto-discovery
`app/api/v1/router.py` includes every `app/features/*/router.py` automatically.
`health` is mounted at the root (`/health`), not under `/api/v1`.

## Versioning
For breaking changes, create `app/api/v2/router.py` and mount it in `main.py` under `/api/v2`.

## Where shared things go
- `app/core/`: config, logging, errors, middleware, pagination. Nothing feature-specific.
- Shared across several features but not core? Create its own feature or a small module under `app/core/`.
