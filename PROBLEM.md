# Update or Create Method for Piccolo ORM

## Problem Brief

Add an `update_or_create` method to Piccolo ORM's Objects query interface that provides Django-style update-or-create functionality. This method should retrieve an object from the database based on given conditions, update it with new values if found, or create a new object with those values if not found. This is a common ORM pattern that improves developer productivity by combining query-and-update logic into a single atomic operation.

## Agent Instructions

Implement the `update_or_create` method for Piccolo ORM following these steps:

**Core Implementation:**
1. Create an `UpdateOrCreate` proxy class in `piccolo/query/methods/objects.py` that inherits from `Proxy` and `Generic[TableInstance]`
2. Implement async `run()` method that:
   - Queries for an existing object using the provided `where` clause
   - If found: updates the object with values from `defaults` dict and saves it
   - If not found: creates a new object combining `where` conditions and `defaults`, then saves it
   - Sets `_was_created` attribute to `True`/`False` accordingly
   - Handles prefetch relationships correctly
3. Add `update_or_create()` method to the `Objects` class that returns an `UpdateOrCreate` instance

**Testing Requirements:**
- Create comprehensive tests in `tests/query/methods/test_update_or_create.py` covering:
  - Simple and complex where clauses for both create and update paths
  - Multiple field updates
  - Prefetch functionality with both new and existing objects
  - Non-nullable foreign key handling
  - Verify `_was_created` flag behavior

**Acceptance Criteria:**
- All new tests pass for SQLite, PostgreSQL, and CockroachDB
- Implementation follows existing code patterns (see `GetOrCreate` class as reference)
- Method signature: `update_or_create(where: Combinable, defaults: Optional[dict[Column, Any]] = None)`
- Behavior matches Django's `update_or_create` semantics

## Test Assumptions

**Public Interface:**
- Class: `UpdateOrCreate` in `piccolo/query/methods/objects.py`
- Method: `Objects.update_or_create(where, defaults=None)` returns `UpdateOrCreate[TableInstance]`
- Async method: `UpdateOrCreate.run(node=None, in_pool=True)` returns `TableInstance`
- Instance attribute: `_was_created` (bool) indicates if object was created (`True`) or updated (`False`)
