# Quantum Network Phase 1 Testbed specification

Setup specifications for the 3-node fragmentation testbed

| **Field** | **Value** |
| --- | --- |
| Document purpose | Node configuration evidence for quantum-network phase-1 |
| Source | docs/02-validation/quantum-network-phase1-nodes.ai-native.json |
| Last inventory | 2026-05-11 |
| Scope | fsn, nbg and hel fragnodes within the 10.100.0.0/24 WireGuard testbed |
| Security note | No passwords, private keys, bearer tokens, recovery codes or host-key secrets included. |

## 1. Purpose and scope

This document records the node configuration of the quantum-network phase-1 testbed. It describes which nodes are part of the test setup, what role they fulfil, which internal fragnode endpoints are used and which runtime and security characteristics are relevant for the test.

## 2. Summary of node setup

| **Node** | **Role** | **Internal fragnode API** | **Location / jurisdiction** | **Runtime status** |
| --- | --- | --- | --- | --- |
| fsn | Main server + local fragnode | http://10.100.0.1:8000 | Falkenstein, Germany | fragnode v0.1.0 running / healthy |
| nbg | Remote fragnode | http://10.100.0.2:8000 | Nuremberg, Germany | fragnode v0.1.0 running / healthy |
| hel | Remote fragnode | http://10.100.0.3:8000 | Helsinki, Finland | fragnode v0.1.0 running / healthy |

## 3. Node 1 - fsn / main-server-gex44-2952479

| **Component** | **Configuration** |
| --- | --- |
| Node ID | main-server-gex44-2952479 |
| Role | Main server, orchestration control node and local fragnode |
| Provider / type | Hetzner / dedicated root server |
| Server model | GEX44 |
| Hostname | Ubuntu-2204-jammy-amd64-base |
| WireGuard | wg0 \| 10.100.0.1/24 |
| Fragnode API | http://10.100.0.1:8000 |
| OS | Ubuntu 22.04.5 LTS (jammy) |
| Kernel / architecture | 5.15.0-164-generic / x86_64 |
| Runtime | Docker active; fragnode container running / healthy |
| Repository | /opt/pharmacy/repo \| branch main \| commit 27c4d4b |
| Inventory | 2026-05-11T08:39:20+02:00 |
| Location | Falkenstein, Germany |

This node executes the evidence runner, fragmentation and recombination.

This node also acts as fragnode for share pair #1.

The fragnode API is bound to the WireGuard address for the testbed.

## 4. Node 2 - nbg / fragnode-nbg

| **Component** | **Configuration** |
| --- | --- |
| Node ID | fragnode-nbg |
| Role | Remote fragment node for data share and key share |
| Provider / type | Hetzner / cloud fragment node |
| Hostname | fragnode-nbg |
| WireGuard | wg0 \| 10.100.0.2/24 |
| Fragnode API | http://10.100.0.2:8000 |
| OS | Ubuntu 24.04.4 LTS (noble) |
| Kernel / architecture | 6.8.0-107-generic / x86_64 |
| Runtime | Docker active; fragnode container running / healthy |
| Firewall / fail2ban | ufw active, default incoming deny, fail2ban active |
| Inventory | 2026-05-11T08:45:00+02:00 |
| Location | Nuremberg, Germany |

This node retains share pair #2 within the 3-node test setup.

SSH password authentication is disabled according to the inventory.

The fragnode API is intended to be reachable only via the WireGuard address for the testbed.

## 5. Node 3 - hel / fragnode-hel

| **Component** | **Configuration** |
| --- | --- |
| Node ID | fragnode-hel |
| Role | Remote fragment node for data share and key share |
| Provider / type | Hetzner / cloud fragment node |
| Hostname | fragnode-hel |
| WireGuard | wg0 \| 10.100.0.3/24 |
| Fragnode API | http://10.100.0.3:8000 |
| OS | Ubuntu 24.04.4 LTS (noble) |
| Kernel / architecture | 6.8.0-90-generic / x86_64 |
| Runtime | Docker active; fragnode container running / healthy |
| Firewall / fail2ban | ufw active, default incoming deny, fail2ban active |
| Inventory | 2026-05-11T08:45:00+02:00 |
| Location | Helsinki, Finland |

This node retains share pair #3 within the 3-node test setup.

SSH password authentication is disabled according to the inventory.

The fragnode API is intended to be reachable only via the WireGuard address for the testbed.

## 6. Runtime and health validation

During the phase-1 test execution, the three fragnodes were checked via their internal WireGuard endpoints with a health check. The health responses confirmed that the Fragnode API services were reachable and returned service=fragnode and version=0.1.0 for all three nodes.

| **Node** | **Endpoint** | **Health status** | **Meaning** |
| --- | --- | --- | --- |
| fsn | http://10.100.0.1:8000/health | ok | Local fragnode reachable |
| nbg | http://10.100.0.2:8000/health | ok | Remote fragnode reachable |
| hel | http://10.100.0.3:8000/health | ok | Remote fragnode reachable |

## 7. Security and publication note

This document is suitable as an internal node configuration evidence document. For external distribution or inclusion as a public appendix, a further sanitized version may be used in which public IP addresses, login observations and operational security details are limited to what is necessary for the evidence.

No bearer tokens, passwords, private keys or recovery codes are included.

The relevant testbed properties are recorded: node name, role, WireGuard endpoint, fragnode API, OS and runtime status.

The node configuration supports chapter 12 as evidence for the 3-node phase-1 testbed.