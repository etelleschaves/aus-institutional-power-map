# MySuper product model

**Decision status:** Accepted for the Phase 2 pilot  
**Decision date:** 12 September 2026  
**Ontology release:** `0.2.0`

## Decision

A MySuper product is a canonical `product` entity with subtype `mysuper_product`. It is not an alias of an RSE, trustee, scheme or asset.

The APRA Product Unique Identifier is stored as the authoritative external identifier under `apra_product_unique_identifier`. It remains text even when it contains only digits. The product name is a current source label, not an identity key.

An RSE-to-product relationship uses `OFFERS`:

```text
RSE organisation --OFFERS--> MySuper product
```

The relationship records the APRA product type and source extract date as qualifiers. The workbook establishes that the product is current at the extract date. It does not establish the authorisation commencement date, so `valid_from` remains unknown and the extract date is recorded as an `as_of` qualifier.

## Evidence boundary

The current APRA workbook supports product identity and the RSE-to-product mapping. It also names the trustee beside each product, but this release does not create a direct trustee-to-product `RESPONSIBLE_FOR` edge. That stronger relationship will require a source or legal rule that states the responsibility clearly. Until then, the verified trustee-to-RSE and RSE-to-product path preserves the source semantics without turning adjacency into a claim.

Likewise, the current snapshot is not represented as a dated authorisation event. A future authorisation-history source can add that event with an actual decision or commencement date. Annual performance-test outcomes will be modeled as `test_result` events linked to the product, not as mutable product attributes.

## Consequences

- One RSE may offer multiple MySuper products.
- Product identity survives name changes because it is anchored to the Product Unique Identifier.
- Performance-test results can attach to the tested product while governance remains traceable through the RSE and trustee layers.
- Product-specific regulation and formal responsibility can be added later without reclassifying products as organisations or schemes.
- Employer name and employer ABN columns are outside the pilot's persisted scope.

