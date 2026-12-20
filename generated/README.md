# Generated problems

Problems for the IPC domains and their extended versions, in HPDL and HDDL, for testing and for machine
learning. This folder holds a sample only: the first 5 problems of the training set and of the testing set
for each domain and language. The complete sets (700 training and 100 testing problems per domain and
language) are published separately.

```
generated/<domain>/<language>/<training|testing>/<problem>.<ext>
```

`<domain>` is `blocksworld`, `rover`, `satellite` or `transport`, each also with the suffix `-ext`. A problem
of `<domain>-ext` is the problem of `<domain>` with the domain name changed, so that it is used with the
extended domain in `ipc-extended`. The domains are in `ipc` and `ipc-extended`.

## Where the problems come from

| Domain | Source |
|---|---|
| Blocksworld | Problems from the HTN-Maker work: C. Hogg, H. Munoz-Avila and U. Kuter, "HTN-Maker: Learning HTNs with Minimal Additional Knowledge Engineering Required", AAAI 2008, with the files at https://www.cse.lehigh.edu/InSyTe/HTN-MAKER/. |
| Rover | Random instances from `tools/generate_rover.py`. |
| Satellite | Problems of the Q-Maker work (C. Hogg, U. Kuter and H. Munoz-Avila, "Learning Methods to Generate Good Plans: Integrating HTN Learning and Reinforcement Learning", AAAI 2010; files at the same address), converted to HPDL by `tools/convert_satellite.py`. |
| Transport | Random instances from `tools/generate_transport.py`. |

The HDDL problems are conversions of the HPDL problems.

## Tools

- `tools/generate_transport.py` and `tools/generate_rover.py` generate random instances in HPDL. A seed
  fixes an instance, and `--n` generates a batch with consecutive seeds. For example,
  `python3 tools/generate_transport.py --seed 1 --n 100 --outdir out`.
  Rover problems are solvable by construction. Transport road graphs are connected and without self-loops.
- `tools/convert_satellite.py` converts the Satellite problems of Q-Maker to HPDL:
  `python3 tools/convert_satellite.py --input_dir <raw_probs> --output_dir <out>`.

The seeds and options that produced the published sets were not recorded, so the scripts generate
instances of the same kind, not the same files.
