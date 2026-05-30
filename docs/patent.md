# Method and system for cryptographically fragmented distributed storage of data records across geographically and jurisdictionally separated network nodes

**Applicant / inventor:** Charles Doest
**Version:** v1.0 filing version
**Status:** For own filing

> Full patent specification. For a high-level overview of this repository, see the [main README](../README.md).

### Sections

[1. Technical field](#1-technical-field) · [2. Background](#2-background-of-the-invention) · [3. Problem statement](#3-problem-statement) · [4. Core of the invention](#4-core-of-the-invention) · [5. Advantages](#5-advantages-of-the-invention) · [6. Definitions](#6-definitions) · [7. Detailed description](#7-detailed-description-of-a-preferred-embodiment) · [8. AI-Native embodiment](#8-semantically-structured-and-ai-native-embodiment) · [9. Pharmacy example](#9-example-pharmacy-network) · [10. Alternative embodiments](#10-alternative-embodiments) · [11. Technical operation](#11-technical-operation-summarized) · [12. Implementation status](#12-implementation-status-and-evidence) · [13. Non-limiting nature](#13-non-limiting-nature-of-the-examples) · [14. Claims](#14-claims) · [15. Abstract](#15-abstract) · [16. Drawings](#16-drawings)

---

## 1. Technical field

The invention relates to data security, distributed storage, post-quantum-secured network architectures, secret sharing, cryptographic fragmentation, auditable data processing and privacy protection for sensitive digital data records.

More particularly, the invention relates to a method and system in which a digital data record is, prior to storage, canonicalized, encrypted, cryptographically fragmented and distributed over multiple geographically and/or jurisdictionally separated storage nodes, such that compromise of one or more individual nodes is insufficient to reconstruct the original data record or to derive meaningful information about it.

The invention is particularly suitable for data records with high confidentiality requirements, such as medical data, identity and authorization data, audit and event data, legal or financial files, research data and other semantically rich data objects.

## 2. Background of the invention

Digital systems typically store sensitive data in central databases, replicated databases, object stores or cloud storage. Even when such data is stored encrypted, a concentrated risk often remains. When an attacker gains access to the storage location, the encryption key, the key management service, an administrative account or a back-up environment, a substantial portion of the data can still be reconstructed.

In addition, future quantum computers introduce an additional risk. Attacks of the "harvest now, decrypt later" type make it possible to intercept encrypted network traffic or encrypted datasets now and decrypt them later once cryptographic primitives prove insufficiently strong. Post-quantum transport security reduces this risk for network traffic, but does not automatically protect against compromise of storage locations, insiders, administrative environments or back-ups.

Known solutions such as classical encryption, database encryption, key management services, hardware security modules, replication, back-ups and transport security each provide a partial solution. They do not, however, always prevent an individual storage environment, node, cloud region, jurisdiction or administrative layer from containing a usable data fragment. Replication additionally increases availability, but also increases the number of locations where complete or near-complete data may be present.

There is therefore a need for a technical solution in which the data itself is split such that an individual node, or a limited set of nodes, contains no semantically usable information, even when the attacker has strong classical or future quantum computing power, root access on a node, historical network captures or access to back-ups or storage snapshots.

## 3. Problem statement

The invention aims to solve at least one of the following technical problems:

1. Limiting the damage caused by compromise of a storage node by ensuring that an individual node, or an insufficient number of nodes, contains information-theoretically insufficient data to reconstruct the original data record.

2. Protecting stored and transported data against future quantum risks by combining transport security with fragmentation of key and ciphertext.

3. Enabling audit and compliance without the audit logs themselves containing privacy-sensitive plaintext, by storing audit data separately from the data content as non-sensitive metadata and cryptographic hashes.

4. Applying this secure storage and audit architecture to deterministic or agent-based systems, where event logs, agent decisions, agent configurations, lineage and replay information can be securely stored.

## 4. Core of the invention

The invention provides a method in which a data record is first canonically serialized into a binary payload. The payload is then encrypted with a symmetric AEAD algorithm, for example ChaCha20-Poly1305 or AES-GCM, using a per-record generated encryption key and a per-record generated nonce or initialization vector.

Two independent fragmentation layers are then applied:

1. The encryption key is split into key shares according to a threshold secret sharing scheme, for example a k-out-of-n scheme.

2. The encrypted payload is separately split into ciphertext shares, preferably according to an n-out-of-n XOR-based secret sharing scheme.

Subsequently, for each storage node a share pair is composed. A share pair contains exactly one key share and exactly one ciphertext share. Each share pair is sent via a secure transport connection to a different geographically separated storage node.

Reconstruction of the original data record is only possible when the required reconstruction conditions are met. In a preferred embodiment, all n ciphertext shares and at least k key shares are required. In the concrete 3-node embodiment k equals n, so that all three ciphertext shares and all three key shares are required. An attacker who possesses fewer than all required ciphertext shares cannot reconstruct the encrypted payload. An attacker who possesses an insufficient number of key shares cannot reconstruct the key. By combining both conditions, a layered protection is achieved.

An important feature is that the key and the encrypted payload are fragmented independently of each other. Because reconstruction depends on the required combination of key shares and ciphertext shares, an individual share pair in the intended embodiment contains information-theoretically insufficient data to derive the original data record.

## 5. Advantages of the invention

The invention provides, among others, the following technical advantages:

1. An individual node, or an insufficient number of nodes, contains information-theoretically insufficient data to reconstruct the original data record.

2. Reconstruction is only possible when the required key shares and ciphertext shares are available.

3. Geographical and jurisdictional spreading reduces the risk that a single data center, cloud region or legal procedure is sufficient for reconstruction.

4. Post-quantum or hybrid transport security can be combined with storage fragmentation.

5. Audit logs can be configured as hash-only, so that compliance and reconstruction checks are possible without plaintext in the audit trail.

6. The system is applicable to semantically structured records, including records containing event logs, decision logs of software or agent systems, configurations, agent states, causality, lineage, rights and replay information.

## 6. Definitions

In this description, a **data record** is understood to mean: a digital data set that must be stored, read back or reconstructed as a unit. A data record may be unstructured, structured or semantically structured.

A **semantically structured data record** is understood to mean: a data record in which fields, relationships, context, causality, rights, provenance or meaning are explicitly recorded, for example in JSON, XML, CBOR or a comparable format.

**canonical serialization** is understood to mean: the conversion of a data record to a single fixed byte form according to predetermined rules. As a result, the same data record always yields the same payload hash, even if it was originally provided with a different field order, spacing or input formatting.

**payload** is understood to mean: the binary representation of the data record after the data record has been canonicalized or otherwise converted to the input form for encryption and fragmentation.

**ciphertext** is understood to mean: the encrypted output of an encryption process. In this description, this refers to the encrypted form of the payload, which can subsequently be split into ciphertext shares.

**AEAD** is understood to mean: authenticated encryption with associated data, a form of encryption in which confidentiality and integrity verification are combined. Examples include ChaCha20-Poly1305 and AES-GCM.

**ChaCha20-Poly1305** is understood to mean: an AEAD encryption algorithm that combines encryption and integrity verification. ChaCha20 provides the confidentiality of the content. Poly1305 provides the cryptographic integrity verification.

**associated data**, also referred to as **AAD** or **Additional Authenticated Data**, is understood to mean: metadata that need not be secret, but must be cryptographically protected against modification. In AEAD encryption, this metadata is not encrypted, but is included in the integrity verification.

A **nonce** or **initialization vector** is understood to mean: a unique technical value that is used per encryption operation or per data record, so that the same content does not always produce the same encrypted result.

A **k-out-of-n secret sharing scheme** is understood to mean: a scheme in which a secret is distributed over n shares and in which at least k shares are required to reconstruct the secret.

An **n-out-of-n XOR-based secret sharing scheme** is understood to mean: an XOR-based scheme in which n shares are formed and in which all n shares are required to reconstruct the original value.

A **3-out-of-3 XOR scheme** is understood to mean: an n-out-of-n XOR-based scheme with three shares, in which reconstruction is only possible when all three shares are combined.

A **ciphertext share** is understood to mean: a fragment of the encrypted payload that, by itself, is insufficient to reconstruct the encrypted payload.

A **key share** is understood to mean: a fragment of the encryption key that, by itself, is insufficient to reconstruct the key.

A **share pair** is understood to mean: the combination of one ciphertext share and one key share that is assigned to one storage node or fragnode.

A **storage node** or **fragnode** is understood to mean: a physical or virtual server, storage service, edge node, cloud node, data-center node or other storage system that retains a share pair and can return it on request.

A **bearer token** is understood to mean: a credential by which a requesting client can authenticate itself to a service. In one embodiment, the node does not retain the token itself, but a cryptographic hash thereof.

A **token hash** is understood to mean: a cryptographic hash of a bearer token or comparable credential. When a client presents a token, a hash of it can be computed anew and compared to the stored token hash.

A **constant-time comparison** is understood to mean: a comparison whose processing time does not depend on how many characters or bytes already match. Such a comparison reduces the risk of a timing attack, in which an attacker attempts to deduce, from small differences in processing time, which parts of a secret value such as a token, key or hash match.

**hybrid key exchange** is understood to mean: the construction of a session key from both classical cryptography and post-quantum cryptography, for example by combining an elliptic-curve protocol with a post-quantum key exchange protocol. As a result, the connection remains protected when one of the two cryptographic mechanisms later proves insufficiently secure, and the risk of harvest-now-decrypt-later attacks on network traffic is reduced.

**harvest-now-decrypt-later** is understood to mean: an attack scenario in which encrypted network traffic is collected now with the aim of decrypting it later once more powerful or quantum-capable attack means become available.

A **testbed** is understood to mean: a controlled test or laboratory environment in which a technical solution is validated under realistic but delimited conditions.

A **WireGuard testbed** is understood to mean: a 3-node test environment in which the nodes are connected to each other via WireGuard VPN tunnels and are used via internal endpoints for storage, retrieval and health validation.

An **evidence runner** is understood to mean: a test component that starts a test flow, drives the creation and distribution of share pairs, retrieves share pairs and initiates recombination. An evidence runner can additionally record test results, runtime context and evidence files.

A **hash-only audit trail** or **audit layer** is understood to mean: an audit record in which only non-sensitive metadata and cryptographic hashes are stored, without plaintext of the data record, personal data, bearer tokens, secret keys or other confidential content.

An **audit layer** can be configured as **append-only**. This is understood to mean that audit records are only added and are not overwritten or deleted. As a result, the history of split, storage, retrieval, reconstruction and verification events remains verifiable and reproducible.

Audit logs do not retain or reconstruct content of the data record. When a data record must be reconstructed, this proceeds via the regular secure reconstruction process for key shares and ciphertext shares.

**payload hash** is understood to mean: a cryptographic hash of the entire data record after it has been converted to a fixed, canonical byte form. The payload hash identifies the content of the original data record in a reproducible manner and can be used to verify, before and after reconstruction, that the same data record has been retrieved.

**integrity hash** is understood to mean: a cryptographic hash or verification value of an individually stored or retrieved share pair. The integrity hash does not relate to the entire data record, but to a single share or share pair, and is used to verify that that specific share has remained unchanged during storage, transport or retrieval.

**information-theoretic protection** is, in this description, understood to mean: protection that results from the absence of the shares required for reconstruction. When an insufficient number of shares is available, the fragmentation layer contains insufficient information to derive the original data record.

**agent states** is understood to mean: recorded states, configurations, decision contexts or intermediate results of a software agent or micro-agent, insofar as these can be stored, fragmented, reconstructed or audited as a data record.

**causality relations** is understood to mean: recorded links from which it is apparent which event, input, decision or state has led to a subsequent event, decision or state.

**lineage** is understood to mean: provenance and ancestry information of a data record, decision, agent state or audit event, by which it can be traced from which input, intermediate steps or versions the information in question originated.

## 7. Detailed description of a preferred embodiment

### 7.1 Canonical serialization

A data record is stored via the described method. The data record may, for example, be a medical data object, identity or authorization record, agent decision, event log or JSON object.

The data record is first canonically serialized. This may include, among others, the following steps:

1. normalizing field names;

2. sorting object fields according to a fixed order;

3. normalizing numeric values, timestamps and encodings;

4. removing or standardizing non-decisive representation differences;

5. serializing to a fixed byte representation;

6. computing a payload hash.

This step makes it possible for the same content to reproducibly yield the same input for fragmentation later.

### 7.2 Encryption

The binary payload is encrypted with an AEAD algorithm. A new symmetric key K is generated per data record. A new nonce or initialization vector is also generated per record.

The AEAD encryption produces a ciphertext, including integrity protection, for example an authentication tag. Optionally, associated data is used, such as a record type, schema version, tenant id, policy id or fragmentation profile. This associated data is not encrypted, but is cryptographically protected by the AEAD verification.

### 7.3 Key fragmentation

The key K is split into n key shares. In a preferred embodiment a k-out-of-n threshold secret sharing scheme is used, for example Shamir's Secret Sharing. At least k key shares are then required to reconstruct K.

In a concrete 3-node embodiment, the key can also be split with a 3-out-of-3 XOR scheme. Two random key parts are generated and the third key part is computed by XOR of the key with the two random key parts. In that embodiment, all three key shares are required for reconstruction.

### 7.4 Ciphertext fragmentation

The ciphertext is split, independently of the key, into n ciphertext shares. In a preferred embodiment, an n-out-of-n XOR-based secret sharing scheme is used.

In a 3-node embodiment, for example, two random byte strings R1 and R2 of the same length as the ciphertext C are generated. A third ciphertext share is then computed as:

R3 = C XOR R1 XOR R2

The three ciphertext shares are then R1, R2 and R3. The original ciphertext can only be reconstructed by combining all three shares:

C = R1 XOR R2 XOR R3

An individual ciphertext share is uniformly distributed and contains no information about C by itself. Also, an attacker who possesses only part of the required ciphertext shares cannot reconstruct the ciphertext.

### 7.5 Composition of share pairs

For each storage node, one share pair is composed. A share pair contains:

1. one key share;

2. one ciphertext share;

3. optionally limited metadata, such as a fragment identification number, share index, schema version, timestamp, integrity hash or node identification.

The metadata preferably contains no plaintext of the original data record.

### 7.6 Fragment metadata

At each fragmentation operation, fragment metadata is recorded. This metadata contains no plaintext of the data record, but describes how the related parts of one fragmented data record must be identified, stored, retrieved and recombined.

An important field is fragment_id. fragment_id is understood to mean: the joint identifier by which the related parts of one fragmented data record are designated. The same fragment_id links, among others, the fragment metadata, the share pairs, the ciphertext shares, the key shares, storage and retrieval operations at the fragnodes and later recombination.

The fragment metadata may additionally contain fields such as share indexes, node names, schema versions, nonce or initialization vector, associated authenticated data, payload sizes and integrity hashes. These fields support checks on completeness, ordering, consistency and integrity during storage, retrieval and reconstruction.

### 7.7 Distribution to separated storage nodes

The share pairs are distributed over n different storage nodes. The storage nodes may be geographically separated, for example in different data centers or regions. They may also be jurisdictionally separated, for example under different national legal jurisdictions.

In a concrete embodiment, three nodes are used:

1. a node in Falkenstein, Germany;

2. a node in Nuremberg, Germany;

3. a node in Helsinki, Finland.

This specific node selection is only an example. The invention is applicable to any number of nodes n ≥ 3, with other data centers, providers, countries or network segments.

### 7.8 Transport security

Each share pair is sent via a separate secure transport connection to a storage node. The transport connection may use TLS, mTLS, WireGuard, a privacy-overlay network or a post-quantum-resistant transport layer.

In a preferred embodiment, hybrid key exchange is used, in which a classical elliptic-curve protocol is combined with a post-quantum key exchange protocol. This reduces the risk of harvest-now-decrypt-later attacks on network traffic.

Transport security is supplementary to the fragmentation. Even when transport security later proves insufficient, the storage protection based on the absence of the required share pairs for reconstruction remains.

### 7.9 Storage node service

Each storage node may run a storage service that receives share pairs, retains them and returns them on request. Such a service may, for example, have the following endpoints or functions:

1. health check;

2. statistics;

3. storing a share;

4. retrieving a share;

5. deleting a share;

6. metrics for monitoring.

These functions can be implemented as HTTP endpoints, RPC methods, message handlers, service methods or other suitable service interfaces.

Requests can be authenticated with bearer tokens, client certificates, mTLS, node certificates or a combination thereof. In a concrete embodiment, a bearer token is used of which the node retains a hash and where comparison takes place in constant time.

When returning a share pair, the node can also send along an integrity hash, so that the requesting party can verify that the share fragment is bit-identical to the stored fragment.

### 7.10 Reconstruction

For reconstruction, an authorized recombination module retrieves the required share pairs from the storage nodes. The recombination module verifies integrity hashes, share indexes, metadata and schema versions.

Subsequently the ciphertext is reconstructed from the ciphertext shares. In an n-out-of-n XOR scheme, all n ciphertext shares are required. The key is reconstructed from the key shares. In a k-out-of-n scheme, at least k key shares are required.

The ciphertext is then decrypted with the reconstructed key and nonce. The AEAD verification checks that ciphertext, key, nonce and associated data are consistent. In case of modification or corruption of a share, the verification fails.

### 7.11 Audit and evidence

Every split and recombine operation can generate an append-only audit event. An audit event preferably contains:

1. timestamp;

2. actor or requester identification;

3. fragment id;

4. operation type;

5. schema version;

6. hashes of input, output, metadata or reconstructed payload;

7. node statuses;

8. integrity result;

9. replay or verification status.

The audit event preferably contains only non-sensitive metadata and cryptographic hashes, without plaintext of the data record, bearer tokens, secret keys or other sensitive content. This allows it to be demonstrated that a reconstruction or fragmentation took place without the audit trail itself becoming a new source of data leaks.

In addition to auditing individual split and recombine operations, the audit layer can be used for reconstruction or replay of a complete technical event flow. Successive audit events, hashes, timestamps, actor or requester identifications, node statuses, schema versions and verification results are read in conjunction. This makes it possible to establish afterwards which steps took place, which share pairs were used, whether integrity checks succeeded and whether a reconstruction proceeded according to the prescribed protocol, without the audit trail having to contain plaintext of the data record.

## 8. Semantically structured and AI-Native embodiment

In one embodiment, the invention is applied to semantically structured JSON objects, including AI-Native JSON objects. Such objects may include, among others:

1. events from an event log;

2. agent decisions;

3. agent configurations;

4. agent states;

5. causality relations;

6. lineage;

7. rights and policies;

8. replay information;

9. evidence objects;

10. compliance observations.

For reproducible software or AI agent decisions, it is important that input, configuration, rule sources, output and audit metadata are later verifiable. The invention makes it possible to retain this data semantically and at the same time to fragment it such that individual nodes contain no readable meaning.

A runtime or workflow engine may generate a fragmentation event before or after an agent decision. In one embodiment, fragmentation takes place after a semantically structured record has been established and before this record is presented to a subsequent workflow step.

## 9. Example: pharmacy network

An example application concerns a pharmacy platform in which medical data objects, such as prescriptions or patient files, and authorization data are processed by deterministic micro-agents. The decisions taken by these agents may likewise be recorded as data records to be secured. A data record is canonically serialized, encrypted and fragmented. The resulting share pairs are stored on three fragnodes.

A first fragnode may be located in a German data center, a second fragnode in another German data center and a third fragnode in a Finnish data center. An attacker who compromises one fragnode obtains only one key share and one ciphertext share. In a 3-out-of-3 embodiment, this combination is insufficient to reconstruct the original data record. Even when two fragnodes are compromised, the available shares in this embodiment remain insufficient for reconstruction, because at least one required share is missing.

When an authorized user, application or authorized workflow needs to open the record, the recombination module retrieves the required shares. The ciphertext and key are then reconstructed and the AEAD decryption is performed.

Each fragmentation and each reconstruction is recorded auditably as a hash-only event.

## 10. Alternative embodiments

The invention is not limited to three nodes. The number of nodes may be greater than three. Other threshold values may also be used, depending on the desired security and availability profile.

The AEAD encryption may be performed with ChaCha20-Poly1305, AES-GCM or another suitable scheme for authenticated encryption.

The key fragmentation may be performed with Shamir's Secret Sharing, XOR-based sharing for n-out-of-n, or another cryptographic secret sharing scheme.

In a strict security profile, the ciphertext fragmentation may be n-out-of-n, so that all ciphertext shares are required. In an availability profile, another form of erasure coding or threshold-based payload fragmentation may be used, provided that the individual shares do not contain usable semantic information.

The transport layer may use TLS, mTLS, WireGuard, post-quantum TLS, hybrid key exchange or a privacy-overlay network.

The storage nodes may run as physical servers, virtual machines, containers, edge nodes, data-center services, cloud instances or specialized hardware.

## 11. Technical operation summarized

The technical operation can be summarized as follows:

1. Receive a data record.

2. Serialize the record canonically.

3. Generate a per-record AEAD key and nonce.

4. Encrypt the payload.

5. Split the key into key shares.

6. Split the ciphertext, independently thereof, into ciphertext shares.

7. Form one share pair per node.

8. Send each share pair to a different storage node.

9. Retain only limited metadata centrally.

10. Reconstruct only when the required shares are available.

11. Register split and recombine operations in a hash-only audit trail.

12. Use the audit trail to reconstruct, verify or replay individual operations or a complete technical event flow afterwards.

## 12. Implementation status and evidence

The pharmacy-app codebase is the internal implementation and validation basis for the tested embodiment. This implementation contains, among others:

1. a splitter for 3-out-of-3 fragmentation;

2. a recombiner;

3. fragment types and share metadata;

4. a fragnode FastAPI service;

5. storage and retrieval endpoints;

6. authentication with bearer token or comparable credentials;

7. integrity hashes during storage and retrieval;

The validation carried out, test setup, node configuration, test results and relevant source-code files are recorded in the appendices below.

| **Appendix** | **Appendix/document** | **Explanation / evidence function** |
| --- | --- | --- |
| A | Figures | Architecture and process figures of the invention and the tested embodiment. |
| B | quantum-network-validatiebewijsstuk.docx | Standalone evidence document with test setup, tested components, executed tests, acceptance criteria, results and conclusion. |
| C | quantum-network-testbed-specs.docx | Specification of the 3-node testbed, including node names, roles, endpoints, platform information, health status and node configuration. |
| D | quantum-network-testuitvoering.docx | Step-by-step description of the test execution, including token pre-check, test commands, expected outcomes and interpretation of results. |
| E | Test results | Result files of the **quantum-network-phase1-evidence-run** showing that the internal tests have been executed and completed with status PASSED. |
| F | Source-code base of the core implementation | Source-code base of the core of the tested embodiment, including evidence runner, fragmentation, recombination, fragment data types, transport module, fragnode API service and local share storage: evidence_runner.py, split.py, recombine.py, types.py, transport.py, server.py and storage.py. |

The **quantum-network-phase1-evidence-run** demonstrates that the current internal implementation operationally executes the core mechanism of 3-out-of-3 context fragmentation within a 3-node mesh testbed. The evidence run is an internal execution proof of the tested embodiment and leaves room for later external validations, such as independent cryptographic review, red-team validation, formal verification, HSM validation, PQC-TLS validation and load/performance tests. This implementation is an embodiment example and does not limit the general invention to this software stack.

## 13. Non-limiting nature of the examples

The described implementation serves as a concrete embodiment and validation basis. The claims are formulated more broadly so that embodiments with k-out-of-n key fragmentation, n-out-of-n ciphertext fragmentation, other numbers of nodes, other transport layers and post-quantum or hybrid transport security are also covered.

The described examples, node locations, algorithms, programming languages, endpoints, file paths and concrete implementation details are not intended to be limiting. They serve to make the invention understandable and practicable. The scope of protection is determined by the claims.

Variations that apply the same technical core, namely independent fragmentation of key and encrypted payload over separated nodes with auditable reconstruction, fall within the intended scope of protection.

## 14. Claims

Title: Method and system for cryptographically fragmented distributed storage of data records across geographically and jurisdictionally separated network nodes

Applicant / inventor: Charles Doest

Version: v1.0 filing version

Status: For own filing

**Claim 1 (independent) - Dual-layer fragmentation protocol**

1. Method for the cryptographically fragmented and secured storage of a data record across a network of n geographically separated storage nodes, where n ≥ 3, comprising the steps of:

a) canonically serializing the data record into a binary payload;

b) encrypting the payload with a symmetric authenticated-encryption-with-associated-data algorithm (AEAD) under a per-record generated encryption key K and a per-record generated initialization vector or nonce;

c) splitting the encryption key K into n key shares according to a k-out-of-n threshold secret sharing scheme, wherein at least k key shares are required for reconstruction of K;

d) splitting the encrypted payload obtained in step b) into n ciphertext shares by means of an n-out-of-n XOR-based secret sharing scheme, wherein each individual ciphertext share is uniformly randomly distributed and by itself leaks no information about the encrypted payload;

e) composing n share pairs, wherein each share pair consists of exactly one key share and exactly one ciphertext share;

f) distributing the n share pairs across n different storage nodes, wherein each share pair is sent via a separate secure transport connection to precisely one storage node;

g) reconstructing the data record only when both the required key shares and the required ciphertext shares are available; characterized in that the reconstruction depends on two independent reconstruction conditions, namely reconstruction of the encryption key from the required key shares and reconstruction of the encrypted payload from the required ciphertext shares, wherein an individual storage node contains only one key share and one ciphertext share.

**Claim 2 (dependent on 1) - Fragnode service**

2. Method according to claim 1, characterized in that each storage node runs a storage service that:

a) listens exclusively on a network interface of a privacy-overlay network and not on a public network interface;

b) assigns a unique fragment identification number per received share pair and stores the pair under this identification number;

c) authenticates requests for storage, retrieval and deletion by means of a bearer token a cryptographic hash of which is stored on the node, wherein comparison with the presented token takes place in constant time;

d) on each response to a retrieval request includes a cryptographic integrity hash of the stored share pair in a header field, for verification of bit integrity by the requesting party.

**Claim 3 (dependent on 1 or 2) - Multi-jurisdictional spreading**

3. Method according to claim 1 or 2, characterized in that of the n storage nodes at least two are physically located in data centers that fall under different national legal jurisdictions, such that seizure, failure or compromise of all storage nodes within a single jurisdiction is insufficient for reconstruction of the data record.

**Claim 4 (dependent on 1, 2 or 3) - Auditable fragmentation and recombination with hash-only evidence trail**

4. Method according to any of the preceding claims, characterized in that, on each fragmentation and/or reconstruction of the data record, an append-only audit event is generated that:

a) contains non-sensitive metadata, including a timestamp, an operation type, a requester or actor identification, one or more fragment identification numbers, the involved node identifications, a status or error code, and optionally a policy, schema or algorithm version;

b) contains exclusively cryptographic hash values, such as SHA-256 or stronger, of the original, fragmented or reconstructed data record and of associated metadata;

c) records no plaintext of the data record, no bearer tokens, no secret keys and no other sensitive or confidential content; such that compliance with applicable regulations regarding confidential or regulated data is verifiable without the audit trail itself containing such content.

**Claim 5 (dependent on any of the preceding claims) - Semantically structured records**

5. Method according to any of the preceding claims, characterized in that the data record comprises a semantically structured JSON object containing one or more of the following fields: event-log data, decision logs of software or agent systems, agent configurations, agent states, causality data, lineage data, rights data or replay information.

**Claim 6 (dependent on any of the preceding claims) - Reproducible event flow and replay**

6. Method according to any of the preceding claims, characterized in that the stored data records comprise event-log data, agent decisions, agent configurations, rule-source references, input hashes, output hashes, causality data and replay information, such that a prior event flow or agent decision can later be reproducibly reconstructed, verified and compared without plaintext of the original data record being stored in the audit trail.

**Claim 7 (dependent on any of the preceding claims) - Reproducible canonical hashing**

7. Method according to any of the preceding claims, characterized in that the canonical serialization of step a) takes place deterministically by applying a fixed field order, fixed normalization rules and a stable hash computation, so that identical semantic content yields the same payload hash regardless of original field order or input formatting.

**System claims**

**Claim 8 (independent, system variant of claim 1)**

8. System for the cryptographically fragmented and secured storage of a data record, comprising:

a) a serialization module arranged to canonically serialize the data record into a binary payload;

b) an encryption module arranged to encrypt the payload with a symmetric AEAD algorithm under a per-record generated encryption key K and a per-record generated initialization vector or nonce;

c) a key fragmentation module arranged to split the encryption key K into n key shares according to a k-out-of-n threshold secret sharing scheme;

d) a payload fragmentation module arranged to split the encrypted payload into n ciphertext shares according to an n-out-of-n XOR-based secret sharing scheme;

e) a transport module arranged to send n share pairs, each consisting of exactly one key share and exactly one ciphertext share, via separate secure transport connections to n geographically separated storage nodes;

f) n storage nodes, geographically distributed across at least two jurisdictions, each arranged to receive, store and return share pairs on request;

g) a recombination module arranged to deterministically reconstruct the original data record only after all n ciphertext shares and at least k key shares have been received.

**Claim 9 (dependent on 8) - Post-quantum-resistant transport layer**

9. System according to claim 8, characterized in that the secure transport connection uses a hybrid key exchange that combines both a classical elliptic-curve protocol and a post-quantum key exchange protocol, such that intercepted network traffic is resistant to harvest-now-decrypt-later attacks.

**Claim 10 (dependent on 8 or 9) - Privacy-overlay network**

10. System according to claim 8 or 9, characterized in that the storage nodes are reachable exclusively via a privacy-overlay network and not via public network interfaces.

**Claim 11 (computer program product)**

11. Computer-readable storage medium having stored thereon instructions which, when executed by one or more processors, cause a system according to any of claims 8 to 10 to operate in accordance with a method according to any of claims 1 to 7.

**Explanatory notes to the claims (not part of the claims themselves)**

**Core of the invention:**

- The payload is first encrypted.

- The key is, independently thereof, split into k-out-of-n key shares.

- The encrypted payload is split into n-out-of-n ciphertext shares.

- Each node fragment contains only one key share and one ciphertext share.

- Reconstruction requires two conditions simultaneously: all required ciphertext shares and at least k key shares.

- As a result, compromise of at most n-1 nodes is insufficient for reconstruction, even when the attacker already has enough key shares.

- The audit layer contains exclusively hashes and non-sensitive metadata, without plaintext of the data record, tokens, secret keys or other sensitive content.

## 15. Abstract

Title: Method and system for cryptographically fragmented distributed storage of data records across geographically and jurisdictionally separated network nodes

**Abstract**

The invention relates to a method and system for the secure storage of a data record across multiple geographically and/or jurisdictionally separated storage nodes. The data record is canonically serialized into a binary payload and subsequently encrypted with an authenticated-encryption-with-associated-data algorithm under a per-record generated key. The key is split into key shares, for example according to a k-out-of-n secret sharing scheme, while the encrypted payload is split independently thereof into ciphertext shares, preferably according to an n-out-of-n XOR-based scheme. Per storage node, a share pair is formed that contains exactly one key share and one ciphertext share. Reconstruction requires the prescribed combination of ciphertext shares and key shares. Split and recombine operations are recorded in an append-only hash-only audit trail without plaintext of the data record and without bearer tokens. The audit trail can be used for verification, reconstruction or replay of individual operations and complete technical event flows. The invention is applicable to data records with high confidentiality, integrity or compliance requirements, regardless of the concrete application domain or file format.

## 16. Drawings

### 16.1 Brief description of the drawings

**Figure 1 - Network topology**

Figure 1 shows an application or AI-Native runtime that distributes data records, via a fragmentation module, across multiple geographically and jurisdictionally separated storage nodes. Each storage node retains one share pair. The application or AI-Native runtime initiates reconstruction via a recombination module, which requests the required share pairs from the storage nodes. Split and recombine operations are recorded in a hash-only audit trail.

**Figure 2 - Split flow**

Figure 2 shows the split flow. A data record is canonically serialized into a binary payload, after which the payload is encrypted with AEAD. The key is split into key shares and the ciphertext is split independently thereof into ciphertext shares. Then, per storage node, one share pair is formed, consisting of one key share and one ciphertext share.

**Figure 3 - Recombine flow**

Figure 3 shows the recombine flow. After an authorized reconstruction request, fragment metadata and share pairs are retrieved. The integrity, share indexes and schema versions are verified. The ciphertext is then reconstructed from all required ciphertext shares and the key is reconstructed from at least the required number of key shares. Subsequently, the payload is decrypted via AEAD decryption into the original data record. Successful and failed reconstruction attempts are recorded in a hash-only audit trail.

**Figure 4 - Threat model**

Figure 4 shows the main attack scenarios. The figure illustrates that compromise of one node, fewer than all required nodes, one jurisdiction or historically intercepted network traffic is insufficient to reconstruct the complete ciphertext, the complete key or the original data record.

**Figure 5 - Hash-only audit trail**

Figure 5 shows the hash-only audit trail. Fragmentation and recombination operations supply hashes and non-sensitive metadata to an append-only audit trail. The audit trail contains no plaintext of the data record, no bearer tokens, no secret keys and no other sensitive or confidential content. The audit trail supports compliance, replay and evidence generation.

**Figure 6 - Implementation components 3-node testbed**

Figure 6 shows how the implementation components are distributed across the 3-node testbed. The figure distinguishes between the application or main server, which initiates test execution, fragmentation, recombination and evidence generation, and the individual fragnodes, each of which stores one share pair and makes it available via a secure API.

**Figure 7 - Fragmentation and storage flow**

Figure 7 shows the storage flow within the 3-node testbed. The evidence runner creates a synthetic payload and passes it to the fragmentation module. This module encrypts the payload and splits both the ciphertext and the encryption key into three separate share pairs. Each share pair is then stored via the FastAPI service on the assigned fragnode: fsn, nbg or hel. Each fragnode retains only its own share pair in local SQLite share storage.

**Figure 8 - Retrieval and recombination flow**

Figure 8 shows the retrieval and recombination flow within the 3-node testbed. The evidence runner starts a retrieval request based on the fragment_id and requests the associated share pair from each fragnode. Each fragnode reads its own share pair from local SQLite share storage and returns it via the FastAPI service to the main server. The recombination module joins the three retrieved share pairs, performs decryption and verifies that the recombined payload matches the original synthetic payload.

**Figure 9 - Example of 3-out-of-3 XOR fragmentation**

Figure 9 shows a simplified example of a 3-out-of-3 XOR fragmentation. To split a data record A into three shares, two random shares B and C are first generated. The third share D is computed by XOR combination of A with B and C. The original value A can only be reconstructed by combining the three shares D, B and C.

### 16.2 Associated figure files

- `../figures/Figure 1 - Network topology.png`
- `../figures/Figure 2 - Split-flow.png`
- `../figures/Figure 3 - Recombine flow.png`
- `../figures/Figure 4 - Threat model.png`
- `../figures/Figure 5 - Hash-only audit trail.png`
- `../figures/Figure 6 - Implementation components 3-node testbed.png`
- `../figures/Figure 7 - Fragmentation and storage flow.png`
- `../figures/Figure 8 - Retrieval and recombination flow.png`
- `../figures/Figure 9 - example-of-3-out-of-3-XOR-fragmentation.png`
- `../figures/Figure 10 - VPN tunnels.png`

### 16.3 Drawings

**Figure 1 - Network topology**

![Figure 1 - Network topology](../figures/Figure%201%20-%20Network%20topology.png)

**Figure 2 - Split flow**

![Figure 2 - Split flow](../figures/Figure%202%20-%20Split-flow.png)

**Figure 3 - Recombine flow**

![Figure 3 - Recombine flow](../figures/Figure%203%20-%20Recombine%20flow.png)

**Figure 4 - Threat model**

![Figure 4 - Threat model](../figures/Figure%204%20-%20Threat%20model.png)

**Figure 5 - Hash-only audit trail**

![Figure 5 - Hash-only audit trail](../figures/Figure%205%20-%20Hash-only%20audit%20trail.png)

**Figure 6 - Implementation components 3-node testbed**

![Figure 6 - Implementation components 3-node testbed](../figures/Figure%206%20-%20Implementation%20components%203-node%20testbed.png)

**Figure 7 - Fragmentation and storage flow**

![Figure 7 - Fragmentation and storage flow](../figures/Figure%207%20-%20Fragmentation%20and%20storage%20flow.png)

**Figure 8 - Retrieval and recombination flow**

![Figure 8 - Retrieval and recombination flow](../figures/Figure%208%20-%20Retrieval%20and%20recombination%20flow.png)

**Figure 9 - Example of 3-out-of-3 XOR fragmentation**

![Figure 9 - Example of 3-out-of-3 XOR fragmentation](../figures/Figure%209%20-%20example-of-3-out-of-3-XOR-fragmentation.png)

**Figure 10 - VPN tunnels**

![Figure 10 - VPN tunnels](../figures/Figure%2010%20-%20VPN%20tunnels.png)