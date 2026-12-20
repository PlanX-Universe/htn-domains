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
| `ipc` | Blocksworld, Rover, Satellite and Transport in HPDL. They are translations of the total-order domains of the [IPC 2020 HTN track](https://github.com/panda-planner-dev/ipc2020-domains), which the [IPC 2023 HTN track](https://github.com/ipc2023-htn/ipc2023-domains) reuses (Blocksworld-GTOHP, Rover-GTOHP, Satellite-GTOHP and Transport). The IPC domains and problems in HDDL are in those repositories. |
| `ipc-extended` | The four IPC domains in HPDL and HDDL with additional methods. All methods of the IPC domain are kept, and the added methods, named `e<n>_<task>`, are placed after the methods of their task. Blocksworld adds 2 methods (8 to 10), Rover 2 (16 to 18), Satellite 5 (10 to 15) and Transport 3 (6 to 9). The method `e2_do_clear` of Blocksworld also allows plans that the IPC domain cannot produce. `rover-with-alternatives` (HDDL, domain only) is a different extension of Rover: it adds a `drone` type and drone actions. |
| `generated` | A sample of generated problems for the IPC domains and their extended versions, for testing and machine learning, with the scripts that generate or convert them. See `generated/README.md`. |

## Sources

- `realistic/cafeteria`: the building-automation domain of I. Georgievski, T. A. Nguyen, F. Nizamic,
  B. Setz, A. Lazovik and M. Aiello, "Planning meets activity recognition: Service coordination for
  intelligent buildings", Pervasive and Mobile Computing 38, 110-139, 2017,
  [doi:10.1016/j.pmcj.2017.02.008](https://doi.org/10.1016/j.pmcj.2017.02.008).
- `realistic/deployment`: I. Georgievski, F. Nizamic, A. Lazovik and M. Aiello, "Cloud Ready Applications
  Composed via HTN Planning", IEEE International Conference on Service Oriented Computing and
  Applications, 23-33, 2017, [doi:10.1109/SOCA.2017.19](https://doi.org/10.1109/SOCA.2017.19); and
  I. Georgievski, "HTN Planning Domain for Deployment of Cloud Applications", IPC 2020 HTN track domain
  abstracts, [arXiv:2104.10027](https://arxiv.org/abs/2104.10027).

The HPDL and HDDL versions of a domain are not necessarily one-to-one translations. The HPDL
  Transport domain in `ipc` orders its methods differently from the IPC HDDL domain and gives the
  driving methods preconditions that the HDDL domain does not have.
