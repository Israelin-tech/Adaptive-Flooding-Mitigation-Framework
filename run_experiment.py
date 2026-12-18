from src.patent_model.pipeline import run_experiment

if __name__ == "__main__":
    result = run_experiment()
    print("\n=== ADAPTIVE FLOODING MITIGATION: DEMO SUMMARY ===")
    for key, value in result["summary"].items():
        print(f"{key}: {value}")
    print("\nOutput files saved under data/runtime/")
