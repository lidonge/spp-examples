# What's New in S++ 26.12.2

S++ 26.12.2 is the second patch release of 26.12 “Altair”, dated 2026-12-15. It adds a shared gateway deployment for QService in S++ Enterprise. See the [release notes](/releases/26.12/#26-12-2).

## QService (S++ Enterprise)

- **One space coordinator for several applications.** Low-volume applications can share a standalone gateway to one remote space group. A dedicated space coordinator can still run in the application process (T1) or next to it as a sidecar (T2).
- **Per-application access.** `qservice.boundary.apps` assigns each application an ID, a bearer token and a namespace allowlist. The HTTPS endpoint can also require client certificates. The gateway distinguishes commands, retries, receipt queries and linked reversals by application ID, namespace and request key. Applications with access to the same namespace can share its accounts.
- **Namespace admission at each remote space.** The space uses mutual TLS to identify the space coordinator and checks each business command's namespace against the current membership table. When that coordinator's grant is restricted, the space rejects missing and unauthorized namespaces.

## Deployment and upgrade

Use the standalone `QServiceGatewayMain` launcher with a fresh, empty space group. Deployments with existing accounts need a gateway configured with restored registries and the same application IDs. Upgrade the space coordinator and its remote spaces together for SpaceWire v7.

[QService deployment options](/product/qservice/#space-coordinator) and [Chapter 20 of the book](/book/part-04-consistency-and-execution/20-quantum-execution/#several-space-coordinators) cover the dedicated and shared deployments.
