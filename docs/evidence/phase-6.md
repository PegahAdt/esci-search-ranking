# Phase 6 evidence

Commit 00b46c8, 2026-12-21.

## `python scripts/facts.py gate  # table`

| Topic | Name | Value | Unit | Context |
| --- | --- | --- | --- | --- |
| gate | boosting advantage | -0.002707 | score | log loss difference, 95% CI -0.0083 to 0.0032; v2_s0 |
| gate | chosen policy rerank rate | 0.7 | share | cross-fitted loss within 0.0025; v2_s0 |
| gate | dev AUC logistic | 0.5955 | score | fitted on policy; v2_s0 |
| gate | dev rerank rate at threshold | 0.7006 | share | ; v2_s0 |
| gate | policy AUC boosting | 0.5934 | score | 5-fold, policy; v2_s0 |
| gate | policy AUC logistic | 0.5995 | score | 5-fold, policy; v2_s0 |
| gate | policy log loss boosting | 0.6469 | score | 5-fold, policy; v2_s0 |
| gate | policy log loss logistic | 0.6442 | score | 5-fold, policy; v2_s0 |
| gate | policy positives | 0.3653 | share | queries where reranking gains more than 0.01; v2_s0 |
| gate_study | depth 10 | 0.3528 | ndcg | v2_s0, dev, Protocol B ndcg@10 |
| gate_study | depth 15 | 0.3576 | ndcg | v2_s0, dev, Protocol B ndcg@10 |
| gate_study | depth 20 | 0.358 | ndcg | v2_s0, dev, Protocol B ndcg@10 |
| gate_study | depth 25 | 0.3583 | ndcg | v2_s0, dev, Protocol B ndcg@10 |
| gate_study | depth 5 | 0.3502 | ndcg | v2_s0, dev, Protocol B ndcg@10 |
| gate_study | gate rate 0.00 | 0.3445 | ndcg | v2_s0, dev, Protocol B ndcg@10 |
| gate_study | gate rate 0.25 | 0.3478 | ndcg | v2_s0, dev, Protocol B ndcg@10 |
| gate_study | gate rate 0.50 | 0.3525 | ndcg | v2_s0, dev, Protocol B ndcg@10 |
| gate_study | gate rate 0.75 | 0.3557 | ndcg | v2_s0, dev, Protocol B ndcg@10 |
| gate_study | gate rate 1.00 | 0.3583 | ndcg | v2_s0, dev, Protocol B ndcg@10 |
| gate_tradeoff | rate 0.0 gate | 0.3445 | ndcg | v2_s0, dev, Protocol B ndcg@10, 95% CI 0.3319 to 0.3569 |
| gate_tradeoff | rate 0.0 gate_minus_random | 0 | ndcg | v2_s0, dev, Protocol B ndcg@10, 95% CI 0.0000 to 0.0000 |
| gate_tradeoff | rate 0.0 gate_minus_shallow | 0 | ndcg | v2_s0, dev, Protocol B ndcg@10, 95% CI 0.0000 to 0.0000 |
| gate_tradeoff | rate 0.0 oracle | 0.3445 | ndcg | v2_s0, dev, Protocol B ndcg@10, 95% CI 0.3319 to 0.3569 |
| gate_tradeoff | rate 0.0 random | 0.3445 | ndcg | v2_s0, dev, Protocol B ndcg@10, 95% CI 0.3319 to 0.3569 |
| gate_tradeoff | rate 0.0 shallow | 0.3445 | ndcg | v2_s0, dev, Protocol B ndcg@10, 95% CI 0.3319 to 0.3569 |
| gate_tradeoff | rate 0.1 gate | 0.3451 | ndcg | v2_s0, dev, Protocol B ndcg@10, 95% CI 0.3323 to 0.3575 |
| gate_tradeoff | rate 0.1 gate_minus_random | -0.0007512 | ndcg | v2_s0, dev, Protocol B ndcg@10, 95% CI -0.0020 to 0.0006 |
| gate_tradeoff | rate 0.1 gate_minus_shallow | -0.001983 | ndcg | v2_s0, dev, Protocol B ndcg@10, 95% CI -0.0036 to -0.0004 |
| gate_tradeoff | rate 0.1 oracle | 0.3663 | ndcg | v2_s0, dev, Protocol B ndcg@10, 95% CI 0.3531 to 0.3793 |
| gate_tradeoff | rate 0.1 random | 0.3459 | ndcg | v2_s0, dev, Protocol B ndcg@10, 95% CI 0.3331 to 0.3583 |
| gate_tradeoff | rate 0.1 shallow | 0.3471 | ndcg | v2_s0, dev, Protocol B ndcg@10, 95% CI 0.3343 to 0.3594 |
| gate_tradeoff | rate 0.2 gate | 0.3472 | ndcg | v2_s0, dev, Protocol B ndcg@10, 95% CI 0.3341 to 0.3599 |
| gate_tradeoff | rate 0.2 gate_minus_random | -4.757e-05 | ndcg | v2_s0, dev, Protocol B ndcg@10, 95% CI -0.0018 to 0.0017 |
| gate_tradeoff | rate 0.2 gate_minus_shallow | -0.00251 | ndcg | v2_s0, dev, Protocol B ndcg@10, 95% CI -0.0051 to 0.0001 |
| gate_tradeoff | rate 0.2 oracle | 0.3764 | ndcg | v2_s0, dev, Protocol B ndcg@10, 95% CI 0.3633 to 0.3892 |
| gate_tradeoff | rate 0.2 random | 0.3472 | ndcg | v2_s0, dev, Protocol B ndcg@10, 95% CI 0.3347 to 0.3596 |
| gate_tradeoff | rate 0.2 shallow | 0.3497 | ndcg | v2_s0, dev, Protocol B ndcg@10, 95% CI 0.3366 to 0.3621 |
| gate_tradeoff | rate 0.3 gate | 0.3488 | ndcg | v2_s0, dev, Protocol B ndcg@10, 95% CI 0.3358 to 0.3615 |
| gate_tradeoff | rate 0.3 gate_minus_random | 0.0001889 | ndcg | v2_s0, dev, Protocol B ndcg@10, 95% CI -0.0019 to 0.0023 |
| gate_tradeoff | rate 0.3 gate_minus_shallow | -0.002428 | ndcg | v2_s0, dev, Protocol B ndcg@10, 95% CI -0.0051 to 0.0004 |
| gate_tradeoff | rate 0.3 oracle | 0.3817 | ndcg | v2_s0, dev, Protocol B ndcg@10, 95% CI 0.3684 to 0.3946 |
| gate_tradeoff | rate 0.3 random | 0.3486 | ndcg | v2_s0, dev, Protocol B ndcg@10, 95% CI 0.3360 to 0.3611 |
| gate_tradeoff | rate 0.3 shallow | 0.3512 | ndcg | v2_s0, dev, Protocol B ndcg@10, 95% CI 0.3383 to 0.3638 |
| gate_tradeoff | rate 0.4 gate | 0.3507 | ndcg | v2_s0, dev, Protocol B ndcg@10, 95% CI 0.3377 to 0.3635 |
| gate_tradeoff | rate 0.4 gate_minus_random | 0.0006852 | ndcg | v2_s0, dev, Protocol B ndcg@10, 95% CI -0.0015 to 0.0028 |
| gate_tradeoff | rate 0.4 gate_minus_shallow | -0.001852 | ndcg | v2_s0, dev, Protocol B ndcg@10, 95% CI -0.0050 to 0.0013 |
| gate_tradeoff | rate 0.4 oracle | 0.3833 | ndcg | v2_s0, dev, Protocol B ndcg@10, 95% CI 0.3700 to 0.3963 |
| gate_tradeoff | rate 0.4 random | 0.35 | ndcg | v2_s0, dev, Protocol B ndcg@10, 95% CI 0.3373 to 0.3627 |
| gate_tradeoff | rate 0.4 shallow | 0.3525 | ndcg | v2_s0, dev, Protocol B ndcg@10, 95% CI 0.3395 to 0.3651 |
| gate_tradeoff | rate 0.5 gate | 0.3525 | ndcg | v2_s0, dev, Protocol B ndcg@10, 95% CI 0.3395 to 0.3656 |
| gate_tradeoff | rate 0.5 gate_minus_random | 0.001135 | ndcg | v2_s0, dev, Protocol B ndcg@10, 95% CI -0.0011 to 0.0033 |
| gate_tradeoff | rate 0.5 gate_minus_shallow | -0.002074 | ndcg | v2_s0, dev, Protocol B ndcg@10, 95% CI -0.0050 to 0.0008 |
| gate_tradeoff | rate 0.5 oracle | 0.3833 | ndcg | v2_s0, dev, Protocol B ndcg@10, 95% CI 0.3701 to 0.3963 |
| gate_tradeoff | rate 0.5 random | 0.3514 | ndcg | v2_s0, dev, Protocol B ndcg@10, 95% CI 0.3386 to 0.3639 |
| gate_tradeoff | rate 0.5 shallow | 0.3546 | ndcg | v2_s0, dev, Protocol B ndcg@10, 95% CI 0.3416 to 0.3673 |
| gate_tradeoff | rate 0.6 gate | 0.3537 | ndcg | v2_s0, dev, Protocol B ndcg@10, 95% CI 0.3407 to 0.3668 |
| gate_tradeoff | rate 0.6 gate_minus_random | 0.0009558 | ndcg | v2_s0, dev, Protocol B ndcg@10, 95% CI -0.0012 to 0.0030 |
| gate_tradeoff | rate 0.6 gate_minus_shallow | -0.003174 | ndcg | v2_s0, dev, Protocol B ndcg@10, 95% CI -0.0060 to -0.0004 |
| gate_tradeoff | rate 0.6 oracle | 0.3833 | ndcg | v2_s0, dev, Protocol B ndcg@10, 95% CI 0.3701 to 0.3963 |
| gate_tradeoff | rate 0.6 random | 0.3527 | ndcg | v2_s0, dev, Protocol B ndcg@10, 95% CI 0.3399 to 0.3653 |
| gate_tradeoff | rate 0.6 shallow | 0.3569 | ndcg | v2_s0, dev, Protocol B ndcg@10, 95% CI 0.3439 to 0.3699 |
| gate_tradeoff | rate 0.7 gate | 0.3554 | ndcg | v2_s0, dev, Protocol B ndcg@10, 95% CI 0.3422 to 0.3687 |
| gate_tradeoff | rate 0.7 gate_minus_random | 0.00126 | ndcg | v2_s0, dev, Protocol B ndcg@10, 95% CI -0.0007 to 0.0033 |
| gate_tradeoff | rate 0.7 gate_minus_shallow | -0.002361 | ndcg | v2_s0, dev, Protocol B ndcg@10, 95% CI -0.0049 to 0.0002 |
| gate_tradeoff | rate 0.7 oracle | 0.3833 | ndcg | v2_s0, dev, Protocol B ndcg@10, 95% CI 0.3700 to 0.3963 |
| gate_tradeoff | rate 0.7 random | 0.3541 | ndcg | v2_s0, dev, Protocol B ndcg@10, 95% CI 0.3411 to 0.3669 |
| gate_tradeoff | rate 0.7 shallow | 0.3577 | ndcg | v2_s0, dev, Protocol B ndcg@10, 95% CI 0.3447 to 0.3706 |
| gate_tradeoff | rate 0.8 gate | 0.357 | ndcg | v2_s0, dev, Protocol B ndcg@10, 95% CI 0.3440 to 0.3702 |
| gate_tradeoff | rate 0.8 gate_minus_random | 0.001483 | ndcg | v2_s0, dev, Protocol B ndcg@10, 95% CI -0.0001 to 0.0031 |
| gate_tradeoff | rate 0.8 gate_minus_shallow | -0.001004 | ndcg | v2_s0, dev, Protocol B ndcg@10, 95% CI -0.0033 to 0.0014 |
| gate_tradeoff | rate 0.8 oracle | 0.3814 | ndcg | v2_s0, dev, Protocol B ndcg@10, 95% CI 0.3681 to 0.3944 |
| gate_tradeoff | rate 0.8 random | 0.3555 | ndcg | v2_s0, dev, Protocol B ndcg@10, 95% CI 0.3426 to 0.3683 |
| gate_tradeoff | rate 0.8 shallow | 0.358 | ndcg | v2_s0, dev, Protocol B ndcg@10, 95% CI 0.3451 to 0.3708 |
| gate_tradeoff | rate 0.9 gate | 0.3579 | ndcg | v2_s0, dev, Protocol B ndcg@10, 95% CI 0.3450 to 0.3713 |
| gate_tradeoff | rate 0.9 gate_minus_random | 0.000994 | ndcg | v2_s0, dev, Protocol B ndcg@10, 95% CI -0.0001 to 0.0022 |
| gate_tradeoff | rate 0.9 gate_minus_shallow | -0.0002502 | ndcg | v2_s0, dev, Protocol B ndcg@10, 95% CI -0.0017 to 0.0012 |
| gate_tradeoff | rate 0.9 oracle | 0.3748 | ndcg | v2_s0, dev, Protocol B ndcg@10, 95% CI 0.3618 to 0.3880 |
| gate_tradeoff | rate 0.9 random | 0.3569 | ndcg | v2_s0, dev, Protocol B ndcg@10, 95% CI 0.3440 to 0.3700 |
| gate_tradeoff | rate 0.9 shallow | 0.3581 | ndcg | v2_s0, dev, Protocol B ndcg@10, 95% CI 0.3452 to 0.3712 |
| gate_tradeoff | rate 1.0 gate | 0.3583 | ndcg | v2_s0, dev, Protocol B ndcg@10, 95% CI 0.3453 to 0.3715 |
| gate_tradeoff | rate 1.0 gate_minus_random | 0 | ndcg | v2_s0, dev, Protocol B ndcg@10, 95% CI 0.0000 to 0.0000 |
| gate_tradeoff | rate 1.0 gate_minus_shallow | 0 | ndcg | v2_s0, dev, Protocol B ndcg@10, 95% CI 0.0000 to 0.0000 |
| gate_tradeoff | rate 1.0 oracle | 0.3583 | ndcg | v2_s0, dev, Protocol B ndcg@10, 95% CI 0.3453 to 0.3715 |
| gate_tradeoff | rate 1.0 random | 0.3583 | ndcg | v2_s0, dev, Protocol B ndcg@10, 95% CI 0.3453 to 0.3715 |
| gate_tradeoff | rate 1.0 shallow | 0.3583 | ndcg | v2_s0, dev, Protocol B ndcg@10, 95% CI 0.3453 to 0.3715 |

## `cut -d, -f1,2,3,6,9,12,15,16,17,19,20,21 results/gate_tradeoff_dev.csv`

```
rerank_rate,rerank_cpu_ms,gate,random,shallow,oracle,gate_minus_random,gate_minus_random_lo,gate_minus_random_hi,gate_minus_shallow,gate_minus_shallow_lo,gate_minus_shallow_hi
0.0,0.0,0.34447526073837226,0.34447526073837226,0.34447526073837226,0.34447526073837226,0.0,0.0,0.0,0.0,0.0,0.0
0.1,14.545094024999978,0.34510176341015764,0.3458529652469183,0.34708430682091984,0.3663451429620437,-0.0007512018367606636,-0.001995353847575933,0.0005962856222978438,-0.0019825434107622135,-0.003573888284238692,-0.000352098493514961
0.2,29.090188049999956,0.34718310320007134,0.3472306697554644,0.3496933529034674,0.3764113865844646,-4.756655539300822e-05,-0.001830943133364035,0.0017458480052253166,-0.0025102497033960705,-0.005056840221488763,0.00013402375781239632
0.30000000000000004,43.63528207499994,0.34879725549746077,0.3486083742640105,0.351224796514568,0.38165771170482443,0.0001888812334503575,-0.001927621672020428,0.00227224895683264,-0.002427541017107237,-0.005094549792376555,0.0003764443311703344
0.4,58.18037609999991,0.350671233464904,0.34998607877255644,0.35252316338059336,0.38327579185266375,0.0006851546923475046,-0.001526109076548563,0.0027772841223881314,-0.0018519299156893186,-0.004976054477797867,0.0013380735401053302
0.5,72.72547012499989,0.3524990583254526,0.35136378328110257,0.354572626326575,0.383342564555435,0.001135275044350056,-0.0010663537778619143,0.0032580372472778628,-0.002073568001122383,-0.004960317832081941,0.0007508827516048138
0.6000000000000001,87.27056414999988,0.35369724831818095,0.3527414877896486,0.3568713273239384,0.383342564555435,0.0009557605285323274,-0.001214581828583444,0.0030325724527067556,-0.0031740790057574434,-0.006015447241473964,-0.00035362227169477426
0.7000000000000001,101.81565817499985,0.3553787746842202,0.35411919229819466,0.3577394831417605,0.38328219004285013,0.0012595823860255052,-0.0006683282613037601,0.0032873087311350324,-0.0023607084575403003,-0.004907117807552265,0.00017258951395006814
0.8,116.36075219999982,0.35697982727844557,0.3554968968067407,0.35798393830638786,0.38144070412162434,0.0014829304717048485,-6.357938598075713e-05,0.00307759429681521,-0.0010041110279423054,-0.0033042774298988773,0.0013519228433629825
0.9,130.9058462249998,0.35786862845655676,0.3568746013152868,0.35811887729355946,0.3747992969957623,0.0009940271412699566,-0.00014735142627309822,0.0021627436034263752,-0.00025024883700271584,-0.0016551427977506505,0.0011584351032868701
1.0,145.45094024999977,0.35825230582383283,0.35825230582383283,0.35825230582383283,0.35825230582383283,0.0,0.0,0.0,0.0,0.0,0.0
```

## `python scripts/facts.py load/sweep | grep -E 'Topic|---|open 10.0 (latency (mean|p95)|cpu_s_per_query|rerank_rate) '  # table`

| Topic | Name | Value | Unit | Context |
| --- | --- | --- | --- | --- |
| load/sweep.fused_ce.t1.d10 | open 10.0 cpu_s_per_query | 0.125 | s | SLURM 12305055, 4 cores EPYC Turin, 8 GB, container image, k6 on another node, fused_ce threads=1 d10 |
| load/sweep.fused_ce.t1.d10 | open 10.0 latency mean | 125.7 | ms | SLURM 12305055, 4 cores EPYC Turin, 8 GB, container image, k6 on another node, fused_ce threads=1 d10 |
| load/sweep.fused_ce.t1.d10 | open 10.0 latency p95 | 165.8 | ms | SLURM 12305055, 4 cores EPYC Turin, 8 GB, container image, k6 on another node, fused_ce threads=1 d10 |
| load/sweep.fused_ce.t1.d10 | open 10.0 latency p95 worst repeat | 166.3 | ms | SLURM 12305055, 4 cores EPYC Turin, 8 GB, container image, k6 on another node, fused_ce threads=1 d10 |
| load/sweep.fused_ce.t1.d10 | open 10.0 rerank_rate | 1 | share | SLURM 12305055, 4 cores EPYC Turin, 8 GB, container image, k6 on another node, fused_ce threads=1 d10 |
| load/sweep.fused_ce.t1.d15 | open 10.0 cpu_s_per_query | 0.1703 | s | SLURM 12305055, 4 cores EPYC Turin, 8 GB, container image, k6 on another node, fused_ce threads=1 d15 |
| load/sweep.fused_ce.t1.d15 | open 10.0 latency mean | 171 | ms | SLURM 12305055, 4 cores EPYC Turin, 8 GB, container image, k6 on another node, fused_ce threads=1 d15 |
| load/sweep.fused_ce.t1.d15 | open 10.0 latency p95 | 223.2 | ms | SLURM 12305055, 4 cores EPYC Turin, 8 GB, container image, k6 on another node, fused_ce threads=1 d15 |
| load/sweep.fused_ce.t1.d15 | open 10.0 latency p95 worst repeat | 226 | ms | SLURM 12305055, 4 cores EPYC Turin, 8 GB, container image, k6 on another node, fused_ce threads=1 d15 |
| load/sweep.fused_ce.t1.d15 | open 10.0 rerank_rate | 1 | share | SLURM 12305055, 4 cores EPYC Turin, 8 GB, container image, k6 on another node, fused_ce threads=1 d15 |
| load/sweep.fused_ce.t1.d20 | open 10.0 cpu_s_per_query | 0.206 | s | SLURM 12305055, 4 cores EPYC Turin, 8 GB, container image, k6 on another node, fused_ce threads=1 d20 |
| load/sweep.fused_ce.t1.d20 | open 10.0 latency mean | 208.4 | ms | SLURM 12305055, 4 cores EPYC Turin, 8 GB, container image, k6 on another node, fused_ce threads=1 d20 |
| load/sweep.fused_ce.t1.d20 | open 10.0 latency p95 | 278.6 | ms | SLURM 12305055, 4 cores EPYC Turin, 8 GB, container image, k6 on another node, fused_ce threads=1 d20 |
| load/sweep.fused_ce.t1.d20 | open 10.0 latency p95 worst repeat | 279.6 | ms | SLURM 12305055, 4 cores EPYC Turin, 8 GB, container image, k6 on another node, fused_ce threads=1 d20 |
| load/sweep.fused_ce.t1.d20 | open 10.0 rerank_rate | 1 | share | SLURM 12305055, 4 cores EPYC Turin, 8 GB, container image, k6 on another node, fused_ce threads=1 d20 |
| load/sweep.fused_ce.t1.d5 | open 10.0 cpu_s_per_query | 0.0851 | s | SLURM 12305055, 4 cores EPYC Turin, 8 GB, container image, k6 on another node, fused_ce threads=1 d5 |
| load/sweep.fused_ce.t1.d5 | open 10.0 latency mean | 85.57 | ms | SLURM 12305055, 4 cores EPYC Turin, 8 GB, container image, k6 on another node, fused_ce threads=1 d5 |
| load/sweep.fused_ce.t1.d5 | open 10.0 latency p95 | 112.8 | ms | SLURM 12305055, 4 cores EPYC Turin, 8 GB, container image, k6 on another node, fused_ce threads=1 d5 |
| load/sweep.fused_ce.t1.d5 | open 10.0 latency p95 worst repeat | 116.1 | ms | SLURM 12305055, 4 cores EPYC Turin, 8 GB, container image, k6 on another node, fused_ce threads=1 d5 |
| load/sweep.fused_ce.t1.d5 | open 10.0 rerank_rate | 1 | share | SLURM 12305055, 4 cores EPYC Turin, 8 GB, container image, k6 on another node, fused_ce threads=1 d5 |
| load/sweep.gated.t1.r0 | open 10.0 cpu_s_per_query | 0.03753 | s | SLURM 12305054, 4 cores EPYC Turin, 8 GB, container image, k6 on another node, gated threads=1 r0 |
| load/sweep.gated.t1.r0 | open 10.0 latency mean | 37.03 | ms | SLURM 12305054, 4 cores EPYC Turin, 8 GB, container image, k6 on another node, gated threads=1 r0 |
| load/sweep.gated.t1.r0 | open 10.0 latency p95 | 42.86 | ms | SLURM 12305054, 4 cores EPYC Turin, 8 GB, container image, k6 on another node, gated threads=1 r0 |
| load/sweep.gated.t1.r0 | open 10.0 latency p95 worst repeat | 59.25 | ms | SLURM 12305054, 4 cores EPYC Turin, 8 GB, container image, k6 on another node, gated threads=1 r0 |
| load/sweep.gated.t1.r0 | open 10.0 rerank_rate | 0 | share | SLURM 12305054, 4 cores EPYC Turin, 8 GB, container image, k6 on another node, gated threads=1 r0 |
| load/sweep.gated.t1.r0.25 | open 10.0 cpu_s_per_query | 0.0916 | s | SLURM 12305054, 4 cores EPYC Turin, 8 GB, container image, k6 on another node, gated threads=1 r0.25 |
| load/sweep.gated.t1.r0.25 | open 10.0 latency mean | 86.41 | ms | SLURM 12305054, 4 cores EPYC Turin, 8 GB, container image, k6 on another node, gated threads=1 r0.25 |
| load/sweep.gated.t1.r0.25 | open 10.0 latency p95 | 268.9 | ms | SLURM 12305054, 4 cores EPYC Turin, 8 GB, container image, k6 on another node, gated threads=1 r0.25 |
| load/sweep.gated.t1.r0.25 | open 10.0 latency p95 worst repeat | 274.1 | ms | SLURM 12305054, 4 cores EPYC Turin, 8 GB, container image, k6 on another node, gated threads=1 r0.25 |
| load/sweep.gated.t1.r0.25 | open 10.0 rerank_rate | 0.2159 | share | SLURM 12305054, 4 cores EPYC Turin, 8 GB, container image, k6 on another node, gated threads=1 r0.25 |
| load/sweep.gated.t1.r0.5 | open 10.0 cpu_s_per_query | 0.1466 | s | SLURM 12305054, 4 cores EPYC Turin, 8 GB, container image, k6 on another node, gated threads=1 r0.5 |
| load/sweep.gated.t1.r0.5 | open 10.0 latency mean | 144.4 | ms | SLURM 12305054, 4 cores EPYC Turin, 8 GB, container image, k6 on another node, gated threads=1 r0.5 |
| load/sweep.gated.t1.r0.5 | open 10.0 latency p95 | 311.7 | ms | SLURM 12305054, 4 cores EPYC Turin, 8 GB, container image, k6 on another node, gated threads=1 r0.5 |
| load/sweep.gated.t1.r0.5 | open 10.0 latency p95 worst repeat | 320.3 | ms | SLURM 12305054, 4 cores EPYC Turin, 8 GB, container image, k6 on another node, gated threads=1 r0.5 |
| load/sweep.gated.t1.r0.5 | open 10.0 rerank_rate | 0.46 | share | SLURM 12305054, 4 cores EPYC Turin, 8 GB, container image, k6 on another node, gated threads=1 r0.5 |
| load/sweep.gated.t1.r0.75 | open 10.0 cpu_s_per_query | 0.2048 | s | SLURM 12305054, 4 cores EPYC Turin, 8 GB, container image, k6 on another node, gated threads=1 r0.75 |
| load/sweep.gated.t1.r0.75 | open 10.0 latency mean | 204.5 | ms | SLURM 12305054, 4 cores EPYC Turin, 8 GB, container image, k6 on another node, gated threads=1 r0.75 |
| load/sweep.gated.t1.r0.75 | open 10.0 latency p95 | 328.3 | ms | SLURM 12305054, 4 cores EPYC Turin, 8 GB, container image, k6 on another node, gated threads=1 r0.75 |
| load/sweep.gated.t1.r0.75 | open 10.0 latency p95 worst repeat | 329.3 | ms | SLURM 12305054, 4 cores EPYC Turin, 8 GB, container image, k6 on another node, gated threads=1 r0.75 |
| load/sweep.gated.t1.r0.75 | open 10.0 rerank_rate | 0.7375 | share | SLURM 12305054, 4 cores EPYC Turin, 8 GB, container image, k6 on another node, gated threads=1 r0.75 |
| load/sweep.gated.t1.r1 | open 10.0 cpu_s_per_query | 0.242 | s | SLURM 12305054, 4 cores EPYC Turin, 8 GB, container image, k6 on another node, gated threads=1 r1 |
| load/sweep.gated.t1.r1 | open 10.0 latency mean | 246.1 | ms | SLURM 12305054, 4 cores EPYC Turin, 8 GB, container image, k6 on another node, gated threads=1 r1 |
| load/sweep.gated.t1.r1 | open 10.0 latency p95 | 324.6 | ms | SLURM 12305054, 4 cores EPYC Turin, 8 GB, container image, k6 on another node, gated threads=1 r1 |
| load/sweep.gated.t1.r1 | open 10.0 latency p95 worst repeat | 339.7 | ms | SLURM 12305054, 4 cores EPYC Turin, 8 GB, container image, k6 on another node, gated threads=1 r1 |
| load/sweep.gated.t1.r1 | open 10.0 rerank_rate | 1 | share | SLURM 12305054, 4 cores EPYC Turin, 8 GB, container image, k6 on another node, gated threads=1 r1 |
