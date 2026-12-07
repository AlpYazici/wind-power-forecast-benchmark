# Laptop records of the post hoc models

The `model_*.json` files here are the records of the seven post hoc models
trained on the laptop before all training moved to the Linux server
(`server/`), and `seed0_check.json` compares the laptop's seed 0 models with
the frozen ones. None was scored against measured power;
[docs/supplementary.md](../../../docs/supplementary.md), "Laptop runs, kept and
not mixed", describes them.

Two of these records name a model file that no longer exists:
`model_S_C1_seed0.json` (`models/study/supplementary/S_C1_seed0.pt`) and
`model_S_C1_seed1.json` (`models/study/supplementary/S_C1_seed1.pt`). A unit
test overwrote both files, which were then deleted, so their MD5s in these
records cannot be checked; the prediction files the records list are
unchanged. The records are kept as written. The account is in
docs/supplementary.md, [Deviations from the
plan](../../../docs/supplementary.md#deviations-from-the-plan), item 3.
