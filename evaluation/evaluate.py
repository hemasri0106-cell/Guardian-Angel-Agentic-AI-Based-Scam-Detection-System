import sys
import os
import time
import json
import logging
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from concurrent.futures import ThreadPoolExecutor, as_completed
from threading import Lock

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    balanced_accuracy_score,
    matthews_corrcoef,
    cohen_kappa_score,
    confusion_matrix,
    classification_report
)

# Ensure root major folder is in sys.path to import Guardian Angel agents
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(PROJECT_ROOT))

# Import pipeline components cleanly without altering existing code
from agents import (
    input_agent,
    pattern_analysis_agent,
    memory_agent,
    risk_assessor_agent,
    senior_communication_action_agent
)
from external_verification import run_external_verification

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("GuardianAngelEvaluation")

# Configure Matplotlib styling
plt.style.use('ggplot')
plt.rcParams.update({'font.size': 10, 'figure.titlesize': 12})

def process_single_message(row_data):
    """
    Worker function to process a single message row through all agents
    and return detailed prediction and per-agent latency dictionary.
    """
    idx, row = row_data
    msg_id = row['id']
    msg_text = str(row['message'])
    actual_is_scam = int(row['is_scam'])
    actual_scam_type = str(row['scam_type'])

    t0_msg = time.time()
    agent_lat = {}

    # --- STEP 1: InputAgent (Gemini Multimodal Preprocessing & Scam Detection) ---
    t0_agent = time.time()
    input_result = None
    for retry in range(5):
        input_result = input_agent.execute(msg_text)
        if isinstance(input_result, dict) and "error" in input_result and ("429" in str(input_result["error"]) or "RESOURCE_EXHAUSTED" in str(input_result["error"])):
            wait_time = (retry + 1) * 5
            time.sleep(wait_time)
        else:
            break
    t1_agent = time.time()
    agent_lat["Input Agent"] = (t1_agent - t0_agent) * 1000.0

    if not isinstance(input_result, dict) or "error" in input_result:
        detect_output = {"is_scam": False, "scam_type": "None", "risk_score_initial": 0, "confidence": 0, "reason": ["Error in InputAgent"]}
        message_processed = msg_text
    else:
        detect_output = input_result
        message_processed = input_result.get("transcribed_text", msg_text)

    risk_score_initial = int(detect_output.get("risk_score_initial", 0))
    scam_type_detected = detect_output.get("scam_type", "None")

    # --- STEP 2: PatternAnalysisAgent (Deterministic) ---
    t0_agent = time.time()
    pattern_result = pattern_analysis_agent.execute(message_processed)
    t1_agent = time.time()
    agent_lat["Pattern Agent"] = (t1_agent - t0_agent) * 1000.0
    pattern_score = pattern_result.get("pattern_score", 0)

    # --- STEP 3: MemoryAgent (Deterministic SQLite) ---
    t0_agent = time.time()
    memory_result = memory_agent.execute(message_processed, scam_type_detected, risk_score_initial)
    t1_agent = time.time()
    agent_lat["Memory Agent"] = (t1_agent - t0_agent) * 1000.0
    memory_score = memory_result.get("memory_score", 0)

    # --- STEP 4: RiskAssessorAgent (Deterministic) ---
    t0_agent = time.time()
    risk_result = risk_assessor_agent.execute(risk_score_initial, pattern_score, memory_score)
    t1_agent = time.time()
    agent_lat["Risk Agent"] = (t1_agent - t0_agent) * 1000.0

    risk_score_final = risk_result.get("risk_score_final", risk_score_initial)
    risk_level = risk_result.get("risk_level", "Unknown")

    # --- STEP 5: Communication Agent ---
    t0_agent = time.time()
    action_result = senior_communication_action_agent.execute(risk_level)
    t1_agent = time.time()
    agent_lat["Communication Agent"] = (t1_agent - t0_agent) * 1000.0

    # --- STEP 6: External Verification Layer ---
    t0_agent = time.time()
    is_potential_scam = detect_output.get("is_potential_scam", detect_output.get("is_scam", scam_type_detected != "None"))
    verification_triggered = False
    verification_result_str = "None"

    if risk_score_initial >= 80 and is_potential_scam:
        verification_triggered = True
        ext_res, ext_risk = run_external_verification(message_processed)
        verification_result_str = json.dumps(ext_res)
        if ext_risk > 0:
            risk_score_final = min(100, risk_score_final + ext_risk)
            if risk_score_final >= 85:
                risk_level = "Critical"
            elif risk_score_final >= 60:
                risk_level = "High"
    t1_agent = time.time()
    agent_lat["Verification Agent"] = (t1_agent - t0_agent) * 1000.0

    t1_msg = time.time()
    msg_total_latency = (t1_msg - t0_msg) * 1000.0

    # Classification decision logic:
    # Predicted scam if LLM output is_scam is True OR final risk score >= 60
    pred_is_scam = 1 if (detect_output.get("is_scam", False) or risk_score_final >= 60) else 0
    pred_scam_type = scam_type_detected if pred_is_scam == 1 else "None"

    reasons_list = detect_output.get("reason", ["None"])
    reason_str = " | ".join(reasons_list) if isinstance(reasons_list, list) else str(reasons_list)

    print("-" * 48)
    print(f"Original message: {msg_text}")
    print(f"Ground truth label: {actual_is_scam}")
    print(f"Gemini raw response: {detect_output.get('raw_text', detect_output.get('raw', 'N/A'))}")
    print(f"Parsed JSON: {json.dumps(detect_output)}")
    print(f"is_scam: {detect_output.get('is_scam', False)}")
    print(f"risk_score_initial: {risk_score_initial}")
    print(f"pattern_score: {pattern_score}")
    print(f"memory_score: {memory_score}")
    print(f"risk_score_final: {risk_score_final}")
    print(f"external_verification_triggered: {verification_triggered}")
    print(f"risk_level: {risk_level}")
    print(f"final_prediction: {pred_is_scam}")
    print("-" * 48)

    pred_record = {
        "id": msg_id,
        "message": msg_text,
        "actual_is_scam": actual_is_scam,
        "predicted_is_scam": pred_is_scam,
        "actual_scam_type": actual_scam_type,
        "predicted_scam_type": pred_scam_type,
        "risk_score": risk_score_final,
        "confidence": detect_output.get("confidence", 0),
        "execution_time_ms": round(msg_total_latency, 2),
        "pattern_score": pattern_score,
        "memory_score": memory_score,
        "verification_triggered": verification_triggered,
        "verification_result": verification_result_str,
        "risk_level": risk_level,
        "reason": reason_str
    }

    return idx, pred_record, agent_lat

def run_evaluation_pipeline():
    """
    Executes the automated evaluation framework for the Guardian Angel AI Scam Detection System.
    Loads evaluation_dataset.csv, passes every message through the complete agent pipeline in parallel,
    measures per-agent and total execution latencies, calculates comprehensive classification metrics,
    and generates plots & report artifacts under evaluation/.
    """
    eval_dir = PROJECT_ROOT / "evaluation"
    plots_dir = eval_dir / "plots"
    eval_dir.mkdir(parents=True, exist_ok=True)
    plots_dir.mkdir(parents=True, exist_ok=True)

    dataset_path = PROJECT_ROOT / "evaluation_dataset.csv"
    if not dataset_path.exists():
        logger.error(f"Dataset file not found at {dataset_path}. Run generate_evaluation_dataset.py first.")
        return

    logger.info(f"Loading evaluation dataset from {dataset_path}...")
    df_data = pd.read_csv(dataset_path).head(100)

    total_messages = len(df_data)
    logger.info(f"Total benchmark samples loaded: {total_messages}")

    predictions = [None] * total_messages
    agent_latencies = {
        "Input Agent": [0.0] * total_messages,
        "Pattern Agent": [0.0] * total_messages,
        "Memory Agent": [0.0] * total_messages,
        "Risk Agent": [0.0] * total_messages,
        "Verification Agent": [0.0] * total_messages,
        "Communication Agent": [0.0] * total_messages
    }

    logger.info("Beginning parallel multi-worker pipeline execution benchmark...")
    start_time_all = time.time()
    completed_count = 0
    lock = Lock()

    max_workers = 1
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {executor.submit(process_single_message, (idx, row)): idx for idx, row in df_data.iterrows()}
        for future in as_completed(futures):
            idx, pred_record, agent_lat = future.result()
            predictions[idx] = pred_record
            for agent_name, lat_val in agent_lat.items():
                agent_latencies[agent_name][idx] = lat_val

            with lock:
                completed_count += 1
                if completed_count % 25 == 0 or completed_count == total_messages:
                    logger.info(f"Completed {completed_count}/{total_messages} benchmark evaluations...")



    total_eval_time = time.time() - start_time_all
    logger.info(f"Completed evaluation run of {total_messages} messages in {total_eval_time:.2f} seconds.")

    # Convert predictions to DataFrame preserving original ID order
    df_preds = pd.DataFrame(predictions)
    predictions_csv_path = eval_dir / "predictions.csv"
    df_preds.to_csv(predictions_csv_path, index=False, encoding='utf-8')
    logger.info(f"Saved predictions to {predictions_csv_path}")

    # =========================================================================
    # CALCULATE EVALUATION METRICS
    # =========================================================================
    y_true = df_preds["actual_is_scam"].values
    y_pred = df_preds["predicted_is_scam"].values
    y_scores = df_preds["risk_score"].values / 100.0

    acc = float(accuracy_score(y_true, y_pred))
    prec = float(precision_score(y_true, y_pred, zero_division=0))
    rec = float(recall_score(y_true, y_pred, zero_division=0))
    f1 = float(f1_score(y_true, y_pred, zero_division=0))
    bal_acc = float(balanced_accuracy_score(y_true, y_pred))
    mcc = float(matthews_corrcoef(y_true, y_pred))
    kappa = float(cohen_kappa_score(y_true, y_pred))

    try:
        roc_auc = float(roc_auc_score(y_true, y_scores))
    except Exception:
        roc_auc = 0.0

    cm = confusion_matrix(y_true, y_pred)
    tn, fp, fn, tp = cm.ravel()

    print("\n" + "=" * 55)
    print("           DEBUG BENCHMARK EVALUATION METRICS          ")
    print("=" * 55)
    print(f"Total Evaluated Samples: {total_messages}")
    print(f"Accuracy:           {acc * 100:.2f}%")
    print(f"Precision:          {prec * 100:.2f}%")
    print(f"Recall:             {rec * 100:.2f}%")
    print(f"F1 Score:           {f1:.4f}")
    print(f"Balanced Accuracy:  {bal_acc * 100:.2f}%")
    print("-" * 55)
    print("Confusion Matrix:")
    print(f"  True Negatives  (TN): {tn}")
    print(f"  False Positives (FP): {fp}")
    print(f"  False Negatives (FN): {fn}")
    print(f"  True Positives  (TP): {tp}")
    print("=" * 55 + "\n")

    latencies = df_preds["execution_time_ms"].values
    min_lat = float(np.min(latencies))
    max_lat = float(np.max(latencies))
    avg_lat = float(np.mean(latencies))
    med_lat = float(np.median(latencies))
    p95_lat = float(np.percentile(latencies, 95))

    metrics = {
        "dataset_size": total_messages,
        "legitimate_count": int(np.sum(y_true == 0)),
        "scam_count": int(np.sum(y_true == 1)),
        "accuracy": round(acc, 4),
        "precision": round(prec, 4),
        "recall": round(rec, 4),
        "f1": round(f1, 4),
        "balanced_accuracy": round(bal_acc, 4),
        "mcc": round(mcc, 4),
        "kappa": round(kappa, 4),
        "roc_auc": round(roc_auc, 4),
        "true_positives": int(tp),
        "true_negatives": int(tn),
        "false_positives": int(fp),
        "false_negatives": int(fn),
        "min_latency_ms": round(min_lat, 2),
        "max_latency_ms": round(max_lat, 2),
        "average_latency_ms": round(avg_lat, 2),
        "median_latency_ms": round(med_lat, 2),
        "p95_latency_ms": round(p95_lat, 2)
    }

    # Save metrics.json
    metrics_json_path = eval_dir / "metrics.json"
    with open(metrics_json_path, "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=4)
    logger.info(f"Saved metrics to {metrics_json_path}")

    # Save classification_report.txt
    clf_report_str = classification_report(y_true, y_pred, target_names=["Legitimate", "Scam"], digits=4)
    clf_report_path = eval_dir / "classification_report.txt"
    with open(clf_report_path, "w", encoding="utf-8") as f:
        f.write("=== GUARDIAN ANGEL AI - CLASSIFICATION REPORT ===\n\n")
        f.write(clf_report_str)
        f.write(f"\nConfusion Matrix:\nTN: {tn} | FP: {fp}\nFN: {fn} | TP: {tp}\n")
    logger.info(f"Saved classification report to {clf_report_path}")

    # Save latency_report.csv
    latency_df = pd.DataFrame([{
        "metric": k, "value_ms": v
    } for k, v in [
        ("Min Latency", min_lat),
        ("Max Latency", max_lat),
        ("Average Latency", avg_lat),
        ("Median Latency", med_lat),
        ("95th Percentile Latency", p95_lat)
    ]])
    latency_report_path = eval_dir / "latency_report.csv"
    latency_df.to_csv(latency_report_path, index=False)
    logger.info(f"Saved latency report to {latency_report_path}")

    # Save agent_latency.csv & plot
    agent_lat_summary = []
    for agent_name, lat_list in agent_latencies.items():
        agent_lat_summary.append({
            "agent": agent_name,
            "avg_latency_ms": round(float(np.mean(lat_list)), 2),
            "median_latency_ms": round(float(np.median(lat_list)), 2),
            "p95_latency_ms": round(float(np.percentile(lat_list, 95)), 2)
        })
    df_agent_lat = pd.DataFrame(agent_lat_summary)
    agent_lat_csv_path = eval_dir / "agent_latency.csv"
    df_agent_lat.to_csv(agent_lat_csv_path, index=False)
    logger.info(f"Saved agent latency summary to {agent_lat_csv_path}")

    # Agent Latency Plot
    plt.figure(figsize=(9, 5))
    plt.bar(df_agent_lat["agent"], df_agent_lat["avg_latency_ms"], color="#2b5c8f")
    plt.title("Average Execution Latency per Agent (ms)", fontsize=12, fontweight='bold')
    plt.ylabel("Latency (ms)")
    plt.xlabel("Agent Module")
    plt.xticks(rotation=15)
    for i, v in enumerate(df_agent_lat["avg_latency_ms"]):
        plt.text(i, v + 2, f"{v:.1f} ms", ha='center', fontweight='bold')
    plt.tight_layout()
    agent_lat_png_path = eval_dir / "agent_latency.png"
    plt.savefig(agent_lat_png_path, dpi=300)
    plt.close()

    # Save error_analysis.csv (Incorrect predictions only)
    error_df = df_preds[df_preds["actual_is_scam"] != df_preds["predicted_is_scam"]].copy()
    error_csv_path = eval_dir / "error_analysis.csv"
    error_df.to_csv(error_csv_path, index=False, encoding='utf-8')
    logger.info(f"Saved error analysis ({len(error_df)} misclassified samples) to {error_csv_path}")

    # =========================================================================
    # GENERATE VISUALIZATION PLOTS UNDER evaluation/plots/
    # =========================================================================

    # 1. Confusion Matrix Plot
    plt.figure(figsize=(6, 5))
    plt.imshow(cm, interpolation='nearest', cmap=plt.cm.Blues)
    plt.title("Guardian Angel - Confusion Matrix", fontweight='bold')
    plt.colorbar()
    tick_marks = np.arange(2)
    plt.xticks(tick_marks, ["Legitimate (0)", "Scam (1)"])
    plt.yticks(tick_marks, ["Legitimate (0)", "Scam (1)"])

    thresh = cm.max() / 2.
    labels_matrix = [["TN", "FP"], ["FN", "TP"]]
    for i in range(2):
        for j in range(2):
            plt.text(j, i, f"{labels_matrix[i][j]}\n{cm[i, j]}",
                     horizontalalignment="center",
                     color="white" if cm[i, j] > thresh else "black",
                     fontweight='bold', fontsize=12)
    plt.ylabel('Actual Class')
    plt.xlabel('Predicted Class')
    plt.tight_layout()
    plt.savefig(eval_dir / "confusion_matrix.png", dpi=300)
    plt.close()

    # 2. Risk Distribution Plot
    plt.figure(figsize=(8, 5))
    legit_risks = df_preds[df_preds["actual_is_scam"] == 0]["risk_score"]
    scam_risks = df_preds[df_preds["actual_is_scam"] == 1]["risk_score"]
    plt.hist(legit_risks, bins=20, alpha=0.6, label="Legitimate Messages", color="green")
    plt.hist(scam_risks, bins=20, alpha=0.6, label="Scam Messages", color="red")
    plt.title("Risk Score Distribution (Legitimate vs Scam)", fontweight='bold')
    plt.xlabel("Final Risk Score (0-100)")
    plt.ylabel("Count")
    plt.legend()
    plt.tight_layout()
    plt.savefig(plots_dir / "risk_distribution.png", dpi=300)
    plt.close()

    # 3. Scam Type Distribution Plot
    plt.figure(figsize=(10, 5))
    scam_only_df = df_preds[df_preds["actual_is_scam"] == 1]
    actual_scam_counts = scam_only_df["actual_scam_type"].value_counts()
    pred_scam_counts = scam_only_df["predicted_scam_type"].value_counts()

    types_df = pd.DataFrame({"Actual": actual_scam_counts, "Predicted": pred_scam_counts}).fillna(0)
    types_df.plot(kind="bar", figsize=(10, 5), color=["#34495e", "#e74c3c"])
    plt.title("Actual vs Predicted Scam Types Distribution", fontweight='bold')
    plt.xlabel("Scam Category")
    plt.ylabel("Message Count")
    plt.xticks(rotation=25)
    plt.tight_layout()
    plt.savefig(plots_dir / "scam_distribution.png", dpi=300)
    plt.close()

    # 4. Prediction Distribution Plot
    plt.figure(figsize=(7, 5))
    counts_df = pd.DataFrame({
        "Actual": df_preds["actual_is_scam"].value_counts(),
        "Predicted": df_preds["predicted_is_scam"].value_counts()
    }, index=[0, 1])
    counts_df.index = ["Legitimate (0)", "Scam (1)"]
    counts_df.plot(kind="bar", color=["#2ecc71", "#e74c3c"])
    plt.title("Prediction vs Actual Binary Counts", fontweight='bold')
    plt.ylabel("Count")
    plt.xticks(rotation=0)
    plt.tight_layout()
    plt.savefig(plots_dir / "prediction_distribution.png", dpi=300)
    plt.close()

    # 5. Latency Distribution Plot
    plt.figure(figsize=(8, 5))
    plt.hist(latencies, bins=25, color="#8e44ad", edgecolor="black", alpha=0.7)
    plt.axvline(avg_lat, color='red', linestyle='dashed', linewidth=2, label=f'Mean ({avg_lat:.1f} ms)')
    plt.axvline(med_lat, color='yellow', linestyle='dashed', linewidth=2, label=f'Median ({med_lat:.1f} ms)')
    plt.title("End-to-End Pipeline Latency Distribution (ms)", fontweight='bold')
    plt.xlabel("Execution Latency (ms)")
    plt.ylabel("Frequency")
    plt.legend()
    plt.tight_layout()
    plt.savefig(plots_dir / "latency_distribution.png", dpi=300)
    plt.close()

    # =========================================================================
    # PRINT PROFESSIONAL CONSOLE SUMMARY REPORT
    # =========================================================================
    print("\n" + "=" * 50)
    print("      GUARDIAN ANGEL - PIPELINE EVALUATION REPORT      ")
    print("=" * 50)
    print(f"Dataset Size:           {total_messages}")
    print(f"Legitimate Messages:    {metrics['legitimate_count']}")
    print(f"Scam Messages:          {metrics['scam_count']}")
    print("-" * 50)
    print(f"Accuracy:               {acc * 100:.2f}%")
    print(f"Precision:              {prec * 100:.2f}%")
    print(f"Recall:                 {rec * 100:.2f}%")
    print(f"F1 Score:               {f1 * 100:.2f}%")
    print(f"Balanced Accuracy:      {bal_acc * 100:.2f}%")
    print(f"ROC AUC:                {roc_auc:.4f}")
    print(f"MCC:                    {mcc:.4f}")
    print(f"Cohen's Kappa:          {kappa:.4f}")
    print("-" * 50)
    print(f"True Positives (TP):    {tp}")
    print(f"True Negatives (TN):    {tn}")
    print(f"False Positives (FP):   {fp}")
    print(f"False Negatives (FN):   {fn}")
    print("-" * 50)
    print(f"Average Latency:        {avg_lat:.2f} ms")
    print(f"Median Latency:         {med_lat:.2f} ms")
    print(f"95th Percentile Latency:{p95_lat:.2f} ms")
    print("=" * 50)
    print(f"Evaluation completed successfully! All artifacts saved in '{eval_dir}'.")

if __name__ == "__main__":
    run_evaluation_pipeline()
