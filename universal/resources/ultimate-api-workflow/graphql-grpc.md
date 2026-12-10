# GraphQL and gRPC branches (optional)

Use only when the project already uses GraphQL or gRPC, or the user asks for it.

## gRPC

- Never reuse deleted field numbers or names; `reserved` them.
- Check wire compatibility before changing field types.
- Set deadlines, propagate cancellation, and retry only safe/idempotent calls on retryable statuses.
- Errors use gRPC status and details, not HTTP envelopes.

## GraphQL

- Field/object authorization, query depth and complexity limits, pagination.
- Batching (DataLoader) only where it removes real N+1 access. A loader is not authorization.
- Errors use GraphQL error/extensions conventions.

### Request-scoped loader example

Construct once per authenticated request; never export a shared loader. `tenantId` comes from verified server auth, not the payload. Enforce any further authorization in the scoped query too.

```javascript
export function createUserLoader({ DataLoader, db, tenantId }) {
  if (!tenantId) throw new Error('Authenticated tenant required');
  return new DataLoader(async (ids) => {
    const users = await db.user.findMany({
      where: { tenantId, id: { in: [...ids] } },
      select: { id: true, name: true },
    });
    const byId = new Map(users.map((user) => [user.id, user]));
    return ids.map((id) => byId.get(id) ?? null);
  }, { maxBatchSize: 100 }); // Example limit; tune for workload.
}
```

Keep output order and length equal to input; handle missing/unauthorized records as the contract says. Clear or prime request cache entries after mutations. Bound subscription caches separately.

Checks: separate loaders for two tenants share no cache; shuffled database results still map correctly; missing batch items return null.

Sources: [DataLoader](https://github.com/graphql/dataloader#caching-per-request), [Protobuf compatibility](https://protobuf.dev/programming-guides/proto3/#updating).
