Response, warm, abridged to two results ([full](docs/evidence/api-example.md)):

```json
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
   "title": "Bluetooth Running Headphones Workout Earbuds Wireless Earphones Stereo Sweatproof Wireless Earbuds with Mic Noise Cancelling Headset for Workout, Running, Gym, 15 Hours Play Time (Modern)…",
   "score": 0.083333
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
```