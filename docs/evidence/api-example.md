# API example

Real responses of the serving image, artifact `v2_s0` (system 6), recorded by `slurm/api_example.sh` (job 12323517) on a 4-core compute node, one thread per request. Three other queries were sent first, so this request is warm. A single request has no queueing, so its time is below the p95 under load.

```
$ curl -s "http://127.0.0.1:8000/healthz"
{"status":"ok","system":"fused_ce","products":1215854}
$ curl -s "http://127.0.0.1:8000/search?q=wireless+earbuds+for+running&k=3"
{
    "query": "wireless earbuds for running",
    "system": "fused_ce",
    "reranked": true,
    "gate_probability": null,
    "results": [
        {
            "rank": 1,
            "product_id": "B07KR62YBD",
            "title": "Bluetooth Headphones, Wireless Earbuds for Running, Noise Cancelling Headsets for Workout, Sports Earphones Bluetooth 5.0 with Mic, Best Beats Waterproof Cordless Sports Ear Buds for Gym Jogging",
            "score": 0.087121
        },
        {
            "rank": 2,
            "product_id": "B085X1HB1Y",
            "title": "Bluetooth Running Headphones Workout Earbuds Wireless Earphones Stereo Sweatproof Wireless Earbuds with Mic Noise Cancelling Headset for Workout, Running, Gym, 15 Hours Play Time (Modern)\u2026",
            "score": 0.083333
        },
        {
            "rank": 3,
            "product_id": "B01L7PSJFO",
            "title": "Bose SoundSport, Wireless Earbuds, (Sweatproof Bluetooth Headphones for Running and Sports), Black",
            "score": 0.079937
        }
    ],
    "timings_ms": {
        "bm25": 2.951,
        "encode": 37.367,
        "ann": 3.912,
        "fuse": 0.241,
        "rerank": 274.497,
        "total": 318.971
    }
}
$ curl -s "http://127.0.0.1:8000/metrics" | grep -E "^search_(requests|refused)_total"
search_requests_total{reranked="true"} 4.0
```
