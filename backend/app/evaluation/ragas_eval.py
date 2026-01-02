from datasets import Dataset
from ragas import evaluate
from ragas.metrics import faithfulness, answer_relevancy

def run_ragas_eval(question, answer, contexts):
    data = {
        "question": [question],
        "answer": [answer],
        "contexts": [contexts],
    }

    dataset = Dataset.from_dict(data)

    results = evaluate(
        dataset,
        metrics=[faithfulness, answer_relevancy],
    )

    return results
