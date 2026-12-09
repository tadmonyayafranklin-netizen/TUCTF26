# TUCTF Ordering Challenge - Solution

## Challenge
"I found these weird dns packets going out of my ordering website. Are they trying to hide a message?"

## Method
The pcap contains 5 DNS packets querying `*.ordering.com` at 8.8.8.8.
Each query's subdomain label is a hex-encoded 8-character chunk of the flag.
The DNS source ports act as sequence numbers ordering the chunks.

## Flag
```
TUCTF{wow_d0n1_yo3_l0V3_w1R3s@rk}
```

## Breakdown
| Source Port | Hex Label        | Decoded  |
|-------------|------------------|----------|
| 0x4388      | (hex chunk 1)    | TUCTF{wo |
| 0x6825      | (hex chunk 2)    | w_d0n1_y |
| 0xcb74      | (hex chunk 3)    | o3_l0V3_ |
| 0xe077      | (hex chunk 4)    | w1R3s@rk |
| (response)  | 7d               | }        |
