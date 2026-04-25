# Zone & conduit architecture

```mermaid
flowchart LR
  subgraph z_NZ_CTRL["NZ-CTRL<br/>L2_SUPERVISE<br/>SL2"]
    n_NZ_CTRL((zone))
  end
  subgraph z_NZ_DMZ["NZ-DMZ<br/>L3_MES<br/>SL2"]
    n_NZ_DMZ((zone))
  end
  subgraph z_NZ_ENT["NZ-ENT<br/>L4_ENTERPRISE<br/>SL2"]
    n_NZ_ENT((zone))
  end
  subgraph z_NZ_SAFE["NZ-SAFE<br/>L1_SENSE_MANIPULATE<br/>SL3"]
    n_NZ_SAFE((zone))
  end
  z_NZ_CTRL -- airgap: NBC-CTRL-SAFE --> z_NZ_SAFE
  z_NZ_DMZ -- firewall: NBC-DMZ-CTRL --> z_NZ_CTRL
  z_NZ_ENT -- firewall: NBC-ENT-DMZ --> z_NZ_DMZ
```

## SL-T matrix

| Zone | Purdue | SL-T | FR1 | FR2 | FR3 | FR4 | FR5 | FR6 | FR7 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `NZ-CTRL` | L2_SUPERVISE | SL2 | SL2 | SL2 | SL2 | SL2 | SL2 | SL2 | SL2 |
| `NZ-DMZ` | L3_MES | SL2 | SL2 | SL2 | SL2 | SL2 | SL2 | SL2 | SL2 |
| `NZ-ENT` | L4_ENTERPRISE | SL2 | SL2 | SL2 | SL2 | SL2 | SL2 | SL2 | SL2 |
| `NZ-SAFE` | L1_SENSE_MANIPULATE | SL3 | SL3 | SL3 | SL3 | SL3 | SL3 | SL3 | SL3 |
