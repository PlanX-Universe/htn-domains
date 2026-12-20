# HTN domains

HTN planning domains and problems in HPDL and HDDL, collected for the SH planner and for other HTN
planners. Files can be given directly to a planner; SH takes a domain file and a problem file as
paths.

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
| `ipc` | Blocksworld, Rover, Satellite and Transport in HPDL, as used with SH. They are translations of the IPC domains. |
| `ipc-extended` | Extensions of the IPC domains with additional methods, in HPDL and HDDL: `blocksworld`, `rover`, `satellite` and `transport`, and `rover-with-alternatives` (HDDL, domain only), which adds drones and alternative methods to Rover. |

## Not included

- The IPC domains and problems in HDDL are not copied here. They are available from the IPC
  repositories, for example the IPC 2020 HTN track at
  https://github.com/panda-planner-dev/ipc2020-domains.
- The HPDL and HDDL versions of a domain are not necessarily one-to-one translations. The HPDL
  Transport domain in `ipc` orders its methods differently from the IPC HDDL domain and gives the
  driving methods preconditions that the HDDL domain does not have. A planner that commits to the
  first applicable method can behave differently on the two.

## Licence

The licence of this repository has not been decided yet. The IPC domains keep the terms of their source.
