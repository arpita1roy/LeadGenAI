
import json
import time
from pathlib import Path

from app.agent.qualifier import run_qualification


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATASET_PATH = PROJECT_ROOT / "tests" / "evaluation_cases.json"


def evaluate():
    with open(DATASET_PATH, "r", encoding="utf-8") as file:
        test_cases = json.load(file)

    passed = 0
    failed = 0
    execution_times = []

    print("\n===== LEAD QUALIFICATION EVALUATION =====\n")

    for case in test_cases:
        print(f"Running {case['id']}: {case['description']}")

        start_time = time.perf_counter()

        try:
            result = run_qualification(case["conversation"])

            execution_time = time.perf_counter() - start_time
            execution_times.append(execution_time)

            score_correct = (
                result.get("score") == case["expected_score"]
            )

            category_correct = (
                result.get("category") == case["expected_category"]
            )

            fields_correct = all(
                result.get(field) is not None
                for field in case["expected_fields"]
            )

            test_passed = (
                score_correct
                and category_correct
                and fields_correct
            )

            if test_passed:
                passed += 1
                status = "PASS"
            else:
                failed += 1
                status = "FAIL"

            print(f"  Expected score: {case['expected_score']}")
            print(f"  Actual score:   {result.get('score')}")
            print(f"  Expected category: {case['expected_category']}")
            print(f"  Actual category:   {result.get('category')}")
            print(f"  Required fields extracted: {fields_correct}")
            print(f"  Execution time: {execution_time:.2f} seconds")
            print(f"  Result: {status}\n")

        except Exception as error:
            execution_time = time.perf_counter() - start_time
            execution_times.append(execution_time)

            failed += 1
            print("  Result: FAIL")
            print(f"  Execution time: {execution_time:.2f} seconds")
            print(f"  Error: {type(error).__name__}: {error}\n")

    total = len(test_cases)
    accuracy = (passed / total) * 100 if total else 0

    average_time = (
        sum(execution_times) / len(execution_times)
        if execution_times else 0
    )

    print("===== EVALUATION SUMMARY =====")
    print(f"Total tests: {total}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print(f"Pass rate: {accuracy:.2f}%")
    print(f"Average execution time: {average_time:.2f} seconds")


if __name__ == "__main__":
    evaluate()
