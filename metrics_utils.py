# metrics_utils.py
from evaluate import load

bertscore = load("bertscore")
rouge = load("rouge")

def compute_metrics(reference: str, candidate: str, lang="en"):
    bs = bertscore.compute(predictions=[candidate], references=[reference], lang=lang)
    rg = rouge.compute(predictions=[candidate], references=[reference])
    return {
        "bertscore_f1": bs["f1"][0],
        "bertscore_precision": bs["precision"][0],
        "bertscore_recall": bs["recall"][0],
        "rouge1": rg["rouge1"],
        "rougeL": rg["rougeL"]
    }
