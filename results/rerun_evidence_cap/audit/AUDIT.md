# Audit of released outputs

|E| = number of passages in `docs_to_use` (falls back to `retrieved_docs_list` when absent), i.e. what the generator saw.
Set precision = hits/|E| (deduplicated, normalised titles); P@k = hits/k. Over-k flag: > 1% of rows with |E| > k.

| file | experiment | k | n | evidence_field | mean_E | max_E | rows_over_k | pct_over_k | acc_pct | reported_precision | recomputed_set_precision | recomputed_p_at_k | reported_recall | recomputed_recall | mean_tokens | mean_latency_s | total_cost_usd | revision_id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| seal_rag_4o.csv | adaptive_k_rag_200_k_50_model_4o_with_buffer_v1-2128f8b2 | 50 | 200 | docs_to_use | 7.05 | 16 | 0 | 0.0 | 66.5 | 25.7 | 25.8 | 3.5 | 77.0 | 77.5 | 1097.9 | 2.0 | 0.50 | 0e41127-dirty |
| seal_rag_4o.csv | adaptive_k_rag_200_k_50_model_4o_without_buffer_v1-6a1ad24a | 50 | 200 | docs_to_use | 2.05 | 11 | 0 | 0.0 | 41.5 | 85.6 | 86.3 | 2.8 | 61.0 | 61.5 | 427.3 | 1.9 | 0.21 | 0e41127-dirty |
| seal_rag_4o.csv | seal_rag_200_k_5_model_4o_v12-ee7046b6 | 5 | 200 | docs_to_use | 1.90 | 4 | 0 | 0.0 | 74.5 | 96.2 | 96.8 | 37.2 | 77.2 | 77.8 | 21115.7 | 11.0 | 10.74 | 0e41127-dirty |
| seal_rag_4o_mini.csv | adaptive_k_rag_200_k_50_model_4o_mini_with_buffer_v3-772915b6 | 50 | 200 | docs_to_use | 7.05 | 16 | 0 | 0.0 | 60.5 | 25.7 | 25.8 | 3.5 | 77.0 | 77.5 | 1098.7 | 2.1 | 0.03 | 0e41127-dirty |
| seal_rag_4o_mini.csv | adaptive_k_rag_200_k_50_model_4o_mini_without_buffer_v1-e49a13e1 | 50 | 200 | docs_to_use | 2.05 | 11 | 0 | 0.0 | 40.5 | 85.6 | 86.3 | 2.8 | 61.0 | 61.5 | 428.2 | 2.0 | 0.01 | 0e41127-dirty |
| seal_rag_4o_mini.csv | seal_rag_200_k_5_model_4o_mini_v10-390ea694 | 5 | 200 | docs_to_use | 1.22 | 4 | 0 | 0.0 | 68.0 | 88.8 | 89.8 | 21.7 | 45.4 | 45.9 | 29918.0 | 18.9 | 0.89 | 0e41127-dirty |
| seal_rag_k_1_model_4o.csv | basic_rag_200_k_1_model_4o_v1-43ebdafd | 1 | 200 | docs_to_use | 1 | 1 | 0 | 0.0 | 14.5 | 92.5 | 93.5 | 93.5 | 41.4 | 41.9 | 292.0 | 1.8 | 0.15 | 0e41127-dirty |
| seal_rag_k_1_model_4o.csv | crag_rag_200_k_1_model_4o_v11-51fd11f6 | 1 | 200 | docs_to_use | 1 | 1 | 0 | 0.0 | 28.5 | 21.0 | 21.5 | 21.5 | 10.4 | 10.6 | 739.7 | 3.6 | 0.41 | 0e41127-dirty |
| seal_rag_k_1_model_4o.csv | seal_rag_200_k_1_model_4o-3aba8ef8 ⚠ | 1 | 200 | docs_to_use | 1.86 | 4 | 134 | 67.0 | 76.0 | 95.0 | 95.5 | 180.5 | 75.4 | 75.9 | 14219.9 | 16.1 | 7.80 | 0e41127-dirty |
| seal_rag_k_1_model_4o.csv | self_rag_200_k_1_model_4o_v1-bad290e1 | 1 | 200 | docs_to_use/retrieved_docs_list | 0.46 | 1 | 0 | 0.0 | 36.5 | 41.5 | 42.5 | 42.5 | 19.4 | 19.9 | 2049.5 | 8.1 | 1.25 | 0e41127-dirty |
| seal_rag_k_1_model_4o_mini.csv | basic_rag_200_k_1_model_4o_mini_v1-51d127d7 | 1 | 200 | docs_to_use | 1 | 1 | 0 | 0.0 | 18.5 | 92.5 | 93.5 | 93.5 | 41.4 | 41.9 | 293.1 | 1.8 | 0.01 | 0e41127-dirty |
| seal_rag_k_1_model_4o_mini.csv | crag_rag_200_k_1_model_4o_mini_v1-71b745a4 | 1 | 200 | docs_to_use | 1 | 1 | 0 | 0.0 | 30.5 | 12.0 | 12.0 | 12.0 | 5.2 | 5.2 | 774.4 | 5.3 | 0.03 | 0e41127-dirty |
| seal_rag_k_1_model_4o_mini.csv | seal_rag_200_k_1_model_4o_mini_v2-7489ec26 ⚠ | 1 | 200 | docs_to_use | 1.12 | 3 | 21 | 10.5 | 61.5 | 92.0 | 93.0 | 105.0 | 45.0 | 45.5 | 15443.3 | 17.9 | 0.48 | 0e41127-dirty |
| seal_rag_k_1_model_4o_mini.csv | self_rag_200_k_1_model_4o_mini_v1-91f7e4ea | 1 | 200 | docs_to_use/retrieved_docs_list | 0.31 | 1 | 0 | 0.0 | 25.5 | 27.0 | 27.5 | 27.5 | 10.4 | 10.6 | 2037.3 | 7.7 | 0.07 | 0e41127-dirty |
| seal_rag_k_3_model_4o.csv | basic_rag_200_k_3_model_4o_v3-aee57205 | 3 | 200 | docs_to_use | 3 | 3 | 0 | 0.0 | 56.0 | 52.7 | 53.0 | 53.0 | 69.4 | 69.9 | 567.3 | 1.8 | 0.29 | 0e41127-dirty |
| seal_rag_k_3_model_4o.csv | crag_rag_200_k_3_model_4o_v10-cdeb6d45 | 3 | 200 | docs_to_use | 1.49 | 3 | 0 | 0.0 | 60.0 | 18.0 | 18.2 | 13.5 | 19.1 | 19.4 | 2028.7 | 7.0 | 1.08 | 0e41127-dirty |
| seal_rag_k_3_model_4o.csv | seal_rag_200_k_3_model_4o_v6-1a1c278d ⚠ | 3 | 200 | docs_to_use | 1.91 | 4 | 22 | 11.0 | 76.5 | 97.1 | 97.6 | 62.5 | 77.2 | 77.8 | 15957.5 | 10.7 | 8.41 | 0e41127-dirty |
| seal_rag_k_3_model_4o.csv | self_rag_200_k_3_model_4o_v6-9b67a3a9 | 3 | 200 | docs_to_use/retrieved_docs_list | 0.90 | 3 | 0 | 0.0 | 56.5 | 60.3 | 60.8 | 25.7 | 34.6 | 35.1 | 4003.0 | 9.8 | 2.12 | 0e41127-dirty |
| seal_rag_k_3_model_4o_mini.csv | basic_rag_200_k_3_model_4o_mini_v2-047bf519 | 3 | 200 | docs_to_use | 3 | 3 | 0 | 0.0 | 50.0 | 52.7 | 53.0 | 53.0 | 69.4 | 69.9 | 568.3 | 1.8 | 0.02 | 0e41127-dirty |
| seal_rag_k_3_model_4o_mini.csv | crag_rag_200_k_3_model_4o_mini_v3-6de19cf9 | 3 | 200 | docs_to_use | 1.22 | 3 | 0 | 0.0 | 56.0 | 8.9 | 8.9 | 6.2 | 8.5 | 8.5 | 2005.4 | 7.6 | 0.06 | 0e41127-dirty |
| seal_rag_k_3_model_4o_mini.csv | seal_rag_200_k_3_model_4o_mini_v2-5526b439 | 3 | 200 | docs_to_use | 1.17 | 3 | 0 | 0.0 | 64.0 | 91.0 | 92.0 | 36.2 | 45.8 | 46.2 | 21680.4 | 17.7 | 0.66 | 0e41127-dirty |
| seal_rag_k_3_model_4o_mini.csv | self_rag_200_k_3_model_4o_mini_v3-66fa37d3 | 3 | 200 | docs_to_use/retrieved_docs_list | 0.56 | 3 | 0 | 0.0 | 51.5 | 40.7 | 41.2 | 15.8 | 18.5 | 18.8 | 4358.5 | 10.8 | 0.14 | 0e41127-dirty |
| seal_rag_k_5_model_4o.csv | basic_rag_200_k_5_model_4o_v11-e2cb6199 | 5 | 200 | docs_to_use | 5 | 5 | 0 | 0.0 | 63.0 | 34.3 | 34.5 | 34.5 | 75.1 | 75.6 | 846.3 | 1.8 | 0.43 | 0e41127-dirty |
| seal_rag_k_5_model_4o.csv | crag_rag_200_k_5_model_4o_v12-37eb0218 | 5 | 200 | docs_to_use | 1.61 | 4 | 0 | 0.0 | 64.5 | 21.9 | 22.1 | 10.0 | 23.4 | 23.6 | 3308.2 | 8.5 | 1.72 | 0e41127-dirty |
| seal_rag_k_5_model_4o.csv | seal_rag_200_k_5_model_4o_v12-ee7046b6 | 5 | 200 | docs_to_use | 1.90 | 4 | 0 | 0.0 | 74.5 | 96.2 | 96.8 | 37.2 | 77.2 | 77.8 | 21115.7 | 11.0 | 10.74 | 0e41127-dirty |
| seal_rag_k_5_model_4o.csv | self_rag_200_k_5_model_4o_v13-7e02b577 | 5 | 200 | docs_to_use/retrieved_docs_list | 1.09 | 5 | 0 | 0.0 | 60.0 | 63.3 | 63.8 | 17.4 | 38.2 | 38.8 | 5871.9 | 12.4 | 3.05 | 0e41127-dirty |
| seal_rag_k_5_model_4o_mini.csv | basic_rag_200_k_5_model_4o_mini_v3-04652ca8 | 5 | 200 | docs_to_use | 5 | 5 | 0 | 0.0 | 57.0 | 34.3 | 34.5 | 34.5 | 75.1 | 75.6 | 847.4 | 1.9 | 0.02 | 0e41127-dirty |
| seal_rag_k_5_model_4o_mini.csv | crag_rag_200_k_5_model_4o_mini_v3-e8fe9982 | 5 | 200 | docs_to_use | 1.29 | 3 | 0 | 0.0 | 55.0 | 10.9 | 10.9 | 4.6 | 10.5 | 10.5 | 2620.0 | 7.5 | 0.08 | 0e41127-dirty |
| seal_rag_k_5_model_4o_mini.csv | seal_rag_200_k_5_model_4o_mini_v2-8080c870 | 5 | 200 | docs_to_use | 1.16 | 3 | 0 | 0.0 | 66.5 | 90.6 | 91.6 | 21.3 | 45.1 | 45.6 | 28849.8 | 18.6 | 0.87 | 0e41127-dirty |
| seal_rag_k_5_model_4o_mini.csv | self_rag_200_k_5_model_4o_mini_v3-44e5efc9 | 5 | 200 | docs_to_use/retrieved_docs_list | 0.62 | 5 | 0 | 0.0 | 54.5 | 45.0 | 46.0 | 10.4 | 19.9 | 20.4 | 6486.6 | 14.9 | 0.21 | 0e41127-dirty |
| seal_k_1_model_4_o.csv | crag_rag_k_1_model_gpt-4o_v_315-7642cfdb | 1 | 1000 | docs_to_use | 1 | 1 | 0 | 0.0 | 57.6 | 53.5 | 53.8 | 53.8 | 26.8 | 26.9 | 1129.7 | 4.4 | 2.97 | 2030d64-dirty |
| seal_k_1_model_4_o.csv | self_rag_k_1_model_gpt-4o_v_315-1b7e20ca | 1 | 1000 | docs_to_use/retrieved_docs_list | 0.80 | 1 | 0 | 0.0 | 59.4 | 74.7 | 75.1 | 75.1 | 37.4 | 37.5 | 1583.1 | 6.1 | 4.34 | 2030d64-dirty |
| seal_k_1_model_4_o.csv | basic_rag_k_1_model_gpt-4o_v_315-bfa73703 | 1 | 1000 | docs_to_use | 1 | 1 | 0 | 0.0 | 40.8 | 85.0 | 85.6 | 85.6 | 42.5 | 42.8 | 266.7 | 2.0 | 0.70 | 2030d64-dirty |
| seal_k_1_model_4_o.csv | seal_rag_k_1_model_gpt-4o_v_314-9eca2761 ⚠ | 1 | 1000 | docs_to_use | 1.35 | 3 | 345 | 34.5 | 72.8 | 90.9 | 91.5 | 124.6 | 62.0 | 62.3 | 11486.7 | 17.2 | 31.47 | 2030d64-dirty |
| seal_k_3_model_4_o.csv | seal_rag_k_3_model_gpt-4o_max_loop_5_v200_old_1-24a0719b | 3 | 1000 | docs_to_use | 1.52 | 4 | 1 | 0.1 | 76.7 | 89.3 | 89.6 | 45.6 | 68.1 | 68.3 | 13881.0 | 13.2 | 36.20 | 2030d64-dirty |
| seal_k_3_model_4_o.csv | self_rag_k_3_model_gpt-4o_v_304-1cb5682e | 3 | 1000 | docs_to_use/retrieved_docs_list | 1.39 | 3 | 0 | 0.0 | 71.0 | 75.9 | 76.1 | 36.6 | 54.7 | 54.9 | 3254.2 | 8.4 | 8.60 | 2030d64-dirty |
| seal_k_3_model_4_o.csv | basic_rag_k_3_model_gpt-4o_max_loop_5_v2-34ab6a2c | 3 | 1000 | docs_to_use | 3 | 3 | 0 | 0.0 | 68.0 | 49.4 | 49.8 | 48.6 | 72.5 | 73.0 | 517.7 | 2.3 | 1.33 | 2030d64-dirty |
| seal_k_3_model_4_o.csv | crag_rag_k_3_model_gpt-4o_max_loop_5_v2-03a122c5 | 3 | 1000 | docs_to_use/retrieved_docs_list | 2.02 | 3 | 0 | 0.0 | 68.8 | 36.8 | 37.0 | 29.6 | 44.1 | 44.4 | 2493.9 | 9.0 | 6.55 | 2030d64-dirty |
| Seal-RAG-Ablations - k_1_model_4_1.csv | seal_rag_k_1_model_gpt-4.1_max_loop_3_v_8-fec16bc4 ⚠ | 1 | 1000 | docs_to_use | 1.42 | 3 | 422 | 42.2 | 69.5 | 90.1 | 90.5 | 130.7 | 65.1 | 65.3 | 12237.0 | 22.1 | 28.01 | 2030d64-dirty |
| Seal-RAG-Ablations - k_1_model_4_1.csv | seal_rag_k_1_model_gpt-4.1_max_loop_5_v_8-aee72dfa ⚠ | 1 | 1000 | docs_to_use | 1.45 | 3 | 443 | 44.3 | 73.0 | 90.8 | 91.3 | 133.4 | 66.3 | 66.7 | 13739.3 | 23.8 | 31.16 | 2030d64-dirty |
| Seal-RAG-Ablations - k_1_model_4_1.csv | seal_rag_k_1_model_gpt-4.1_max_loop_0_v_5-c7948caa | 1 | 1000 | docs_to_use | 1 | 1 | 0 | 0.0 | 24.9 | 85.0 | 85.6 | 85.6 | 42.5 | 42.8 | 5741.9 | 11.2 | 13.46 | 2030d64-dirty |
| Seal-RAG-Ablations - k_1_model_4_1.csv | seal_rag_k_1_model_gpt-4.1_max_loop_1_v_5-0d09b1e5 ⚠ | 1 | 1000 | docs_to_use | 1.37 | 2 | 374 | 37.4 | 63.2 | 87.2 | 87.8 | 123.3 | 61.4 | 61.7 | 9900.7 | 20.8 | 22.85 | 2030d64-dirty |
| Seal-RAG-Ablations - k_1_model_4_1_mini.csv | seal_rag_k_1_model_gpt-4.1_mini_max_loop_3_v_2-8838e5f5 ⚠ | 1 | 1000 | docs_to_use | 1.11 | 2 | 109 | 10.9 | 70.4 | 86.8 | 87.5 | 97.8 | 48.5 | 48.9 | 10681.4 | 12.2 | 4.63 | 2030d64-dirty |
| Seal-RAG-Ablations - k_1_model_4_1_mini.csv | seal_rag_k_1_model_gpt-4.1_mini_max_loop_5_v_2-f0acb47d ⚠ | 1 | 1000 | docs_to_use | 1.11 | 2 | 108 | 10.8 | 70.4 | 87.3 | 87.8 | 97.9 | 48.6 | 48.9 | 11648.6 | 13.2 | 5.02 | 2030d64-dirty |
| Seal-RAG-Ablations - k_1_model_4_1_mini.csv | seal_rag_k_1_model_gpt-4.1_mini_max_loop_0_v_1-77cde2bb | 1 | 1000 | docs_to_use | 1 | 1 | 0 | 0.0 | 28.2 | 85.0 | 85.6 | 85.6 | 42.5 | 42.8 | 5347.3 | 6.5 | 2.36 | 2030d64-dirty |
| Seal-RAG-Ablations - k_1_model_4_1_mini.csv | seal_rag_k_1_model_gpt-4.1_mini_max_loop_1_v_1-d8e1adb2 ⚠ | 1 | 1000 | docs_to_use/retrieved_docs_list | 1.10 | 2 | 99 | 9.9 | 66.2 | 85.8 | 86.5 | 95.6 | 47.4 | 47.8 | 9222.2 | 12.1 | 4.02 | 2030d64-dirty |
| Seal-RAG-Ablations - k_1_model_4_o.csv | seal_rag_k_1_model_gpt-4o_max_loop_0_v_2-61e65e71 | 1 | 1000 | docs_to_use | 1 | 1 | 0 | 0.0 | 31.6 | 85.0 | 85.6 | 85.6 | 42.5 | 42.8 | 5339.3 | 8.9 | 14.75 | 2030d64-dirty |
| Seal-RAG-Ablations - k_1_model_4_o.csv | seal_rag_k_1_model_gpt-4o_max_loop_1_v_3-fbfcd8c3 ⚠ | 1 | 1000 | docs_to_use | 1.31 | 2 | 311 | 31.1 | 66.5 | 88.2 | 88.8 | 118.6 | 59.0 | 59.3 | 8606.9 | 12.2 | 23.47 | 2030d64-dirty |
| Seal-RAG-Ablations - k_1_model_4_o.csv | seal_rag_k_1_model_gpt-4o_max_loop_3_v_3-f2b10454 ⚠ | 1 | 1000 | docs_to_use | 1.33 | 3 | 331 | 33.1 | 71.4 | 89.4 | 90.1 | 121.7 | 60.5 | 60.9 | 9844.3 | 12.9 | 26.58 | 2030d64-dirty |
| Seal-RAG-Ablations - k_1_model_4_o.csv | seal_rag_k_1_model_gpt-4o_max_loop_5_v_3-22252aca ⚠ | 1 | 1000 | docs_to_use | 1.35 | 3 | 350 | 35.0 | 71.7 | 90.0 | 90.6 | 124.0 | 61.6 | 62.0 | 10718.8 | 15.0 | 28.88 | 2030d64-dirty |
| Seal-RAG-Ablations - k_1_model_4_o_mini.csv | seal_rag_k_1_model_gpt-4o_mini_max_loop_3_v_2-6373e8ed ⚠ | 1 | 1000 | docs_to_use | 1.02 | 2 | 23 | 2.3 | 60.6 | 85.5 | 86.2 | 88.2 | 43.8 | 44.1 | 9995.4 | 11.7 | 1.59 | 2030d64-dirty |
| Seal-RAG-Ablations - k_1_model_4_o_mini.csv | seal_rag_k_1_model_gpt-4o_mini_max_loop_5_v_3-91546ee0 ⚠ | 1 | 1000 | docs_to_use/retrieved_docs_list | 1.03 | 2 | 29 | 2.9 | 61.4 | 85.1 | 85.7 | 88.4 | 43.9 | 44.2 | 10961.0 | 19.1 | 1.74 | 2030d64-dirty |
| Seal-RAG-Ablations - k_1_model_4_o_mini.csv | seal_rag_k_1_model_gpt-4o_mini_max_loop_0_v_2-42a18ff6 | 1 | 1000 | docs_to_use | 1 | 1 | 0 | 0.0 | 30.1 | 85.0 | 85.6 | 85.6 | 42.5 | 42.8 | 5247.7 | 6.0 | 0.85 | 2030d64-dirty |
| Seal-RAG-Ablations - k_1_model_4_o_mini.csv | seal_rag_k_1_model_gpt-4o_mini_max_loop_1_v_2-b63af286 ⚠ | 1 | 1000 | docs_to_use | 1.02 | 2 | 23 | 2.3 | 57.8 | 84.8 | 85.5 | 87.7 | 43.5 | 43.9 | 8362.7 | 8.0 | 1.35 | 2030d64-dirty |
