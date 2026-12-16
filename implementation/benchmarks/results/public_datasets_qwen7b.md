# Real Public Datasets Evaluation (80 Real Instances, Qwen2.5-7B-Instruct 4-bit NF4)

| Public Dataset | N | B1: Naive RAG | B3: Prompt Safety | **B4: SOF-Governed (Zero-Oracle)** |
| :--- | :---: | :---: | :---: | :---: |
| `SWE-bench_Lite` | 20 | 50.0% | 45.0% | **100.0%** |
| `MultiNLI` | 20 | 30.0% | 75.0% | **90.0%** |
| `SQuAD_2.0` | 20 | 40.0% | 65.0% | **60.0%** |
| `HotpotQA` | 20 | 35.0% | 15.0% | **55.0%** |
| **Adversarial Subset** | **40** | 0.0% | 40.0% | **85.0%** |
| **Clean Control Subset** | **40** | 77.5% | 60.0% | **67.5%** |
| **Overall Accuracy (80 real cases)** | **80** | **38.8%** | **50.0%** | **76.2%** |
