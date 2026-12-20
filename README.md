# HTN domains

HTN planning domains and problems in HPDL and HDDL, collected for the SH planner and for other HTN
planners.

## Layout

```
<group>/<domain>/<language>/domain.<ext>
<group>/<domain>/<language>/problems/<problem>.<ext>
```

`<language>` is `hpdl` or `hddl`, and `<ext>` is the same string. The risk-aware domains have one
more level: `realistic/risk-aware/<domain>/<language>/...`.

| Group | Content |
|---|---|
| `realistic` | `cafeteria` and `deployment` (HPDL), and `risk-aware` with `satellite` and `self-driving-car` (HDDL). |
| `ipc` | Blocksworld, Rover, Satellite and Transport in HPDL. They are translations of the IPC domains. |
| `ipc-extended` | Extensions of the IPC domains with additional methods, in HPDL and HDDL: `blocksworld`, `rover`, `satellite` and `transport`, and `rover-with-alternatives` (HDDL, domain only), which adds drones and alternative methods to Rover. |

The HPDL and HDDL versions of a domain are not necessarily one-to-one translations. The HPDL
  Transport domain in `ipc` orders its methods differently from the IPC HDDL domain and gives the
  driving methods preconditions that the HDDL domain does not have.
