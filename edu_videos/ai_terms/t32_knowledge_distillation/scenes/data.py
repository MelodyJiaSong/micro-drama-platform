from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from sklearn.datasets import load_digits

HERE = Path(__file__).resolve().parent
SEED = 42


def softmax(logits: np.ndarray, temperature: float = 1.0) -> np.ndarray:
    z = logits / temperature
    z = z - z.max(axis=1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(axis=1, keepdims=True)


def parameter_count(sizes: tuple[int, ...]) -> int:
    return sum(a * b + b for a, b in zip(sizes[:-1], sizes[1:]))


class Network:
    def __init__(self, sizes: tuple[int, ...], seed: int) -> None:
        rng = np.random.default_rng(seed)
        self.weights = [rng.normal(0, np.sqrt(2 / a), (a, b)) for a, b in zip(sizes[:-1], sizes[1:])]
        self.biases = [np.zeros(b) for b in sizes[1:]]
        self.mw = [np.zeros_like(w) for w in self.weights]
        self.vw = [np.zeros_like(w) for w in self.weights]
        self.mb = [np.zeros_like(b) for b in self.biases]
        self.vb = [np.zeros_like(b) for b in self.biases]
        self.step = 0

    def copy(self) -> "Network":
        other = Network((1, 1), 0)
        other.weights = [w.copy() for w in self.weights]
        other.biases = [b.copy() for b in self.biases]
        other.mw = [np.zeros_like(w) for w in self.weights]
        other.vw = [np.zeros_like(w) for w in self.weights]
        other.mb = [np.zeros_like(b) for b in self.biases]
        other.vb = [np.zeros_like(b) for b in self.biases]
        return other

    def forward(self, x: np.ndarray) -> tuple[np.ndarray, list[np.ndarray]]:
        activations = [x]
        a = x
        for i, (w, b) in enumerate(zip(self.weights, self.biases)):
            z = a @ w + b
            a = np.maximum(z, 0) if i < len(self.weights) - 1 else z
            activations.append(a)
        return a, activations

    def predict(self, x: np.ndarray) -> np.ndarray:
        return self.forward(x)[0].argmax(axis=1)

    def train(self, x: np.ndarray, y: np.ndarray, *, epochs: int, seed: int,
              teacher_logits: np.ndarray | None = None, temperature: float = 1.0,
              alpha: float = 0.0, lr: float = 0.003) -> None:
        rng = np.random.default_rng(seed)
        n = len(x)
        onehot = np.eye(10)[y]
        for _ in range(epochs):
            order = rng.permutation(n)
            for start in range(0, n, 64):
                idx = order[start:start + 64]
                xb, yb = x[idx], onehot[idx]
                logits, acts = self.forward(xb)
                p = softmax(logits)
                delta = (1 - alpha) * (p - yb)
                if teacher_logits is not None and alpha:
                    q = softmax(teacher_logits[idx], temperature)
                    pt = softmax(logits, temperature)
                    delta = delta + alpha * temperature * (pt - q)
                delta /= len(idx)
                gw = [np.empty_like(w) for w in self.weights]
                gb = [np.empty_like(b) for b in self.biases]
                for j in reversed(range(len(self.weights))):
                    gw[j] = acts[j].T @ delta
                    gb[j] = delta.sum(axis=0)
                    if j:
                        delta = (delta @ self.weights[j].T) * (acts[j] > 0)
                self.step += 1
                for j in range(len(self.weights)):
                    for param, grad, m, v in ((self.weights[j], gw[j], self.mw[j], self.vw[j]),
                                              (self.biases[j], gb[j], self.mb[j], self.vb[j])):
                        m *= 0.9
                        m += 0.1 * grad
                        v *= 0.999
                        v += 0.001 * grad * grad
                        param -= lr * (m / (1 - 0.9 ** self.step)) / (np.sqrt(v / (1 - 0.999 ** self.step)) + 1e-8)


def split(y: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    rng = np.random.default_rng(SEED)
    parts: list[list[int]] = [[], [], []]
    for label in range(10):
        ids = rng.permutation(np.flatnonzero(y == label))
        n = len(ids)
        parts[0].extend(ids[:round(n * .6)])
        parts[1].extend(ids[round(n * .6):round(n * .8)])
        parts[2].extend(ids[round(n * .8):])
    return tuple(rng.permutation(v) for v in parts)


def accuracy(model: Network, x: np.ndarray, y: np.ndarray) -> float:
    return float((model.predict(x) == y).mean() * 100)


def main() -> None:
    digits = load_digits()
    x = digits.data.astype(np.float64) / 16
    y = digits.target.astype(int)
    train, valid, test = split(y)
    teacher_sizes = (64, 128, 64, 10)
    student_sizes = (64, 16, 10)
    teacher = Network(teacher_sizes, 100)
    teacher.train(x[train], y[train], epochs=100, seed=101)
    teacher_train_logits = teacher.forward(x[train])[0]
    initial = Network(student_sizes, 200)
    hard = initial.copy()
    hard.train(x[train], y[train], epochs=100, seed=201)
    candidates = []
    for temperature in (2.0, 3.0, 4.0, 5.0):
        for alpha in (.25, .5, .75):
            model = initial.copy()
            model.train(x[train], y[train], epochs=100, seed=201,
                        teacher_logits=teacher_train_logits, temperature=temperature, alpha=alpha)
            score = accuracy(model, x[valid], y[valid])
            candidates.append((score, temperature, alpha, model))
    score, temperature, alpha, distilled = max(candidates, key=lambda row: row[0])
    result = {
        "note": "由 data.py 真实训练生成，勿手改；固定数据划分和随机种子",
        "samples": len(x), "pixels": list(digits.images[0].shape),
        "split": {"train": len(train), "validation": len(valid), "test": len(test)},
        "seed": SEED, "teacher_sizes": teacher_sizes, "student_sizes": student_sizes,
        "teacher_parameters": parameter_count(teacher_sizes),
        "student_parameters": parameter_count(student_sizes),
        "reduction_percent": round((1 - parameter_count(student_sizes) / parameter_count(teacher_sizes)) * 100, 1),
        "temperature": temperature, "alpha": alpha,
        "validation_selected_accuracy": round(score, 1),
        "accuracy": {
            "teacher": round(accuracy(teacher, x[test], y[test]), 1),
            "hard_student": round(accuracy(hard, x[test], y[test]), 1),
            "distilled_student": round(accuracy(distilled, x[test], y[test]), 1),
        },
        "candidates": [{"temperature": t, "alpha": a, "validation_accuracy": round(s, 1)}
                       for s, t, a, _ in candidates],
    }
    test_logits = teacher.forward(x[test])[0]
    probs = softmax(test_logits, temperature)
    choices = []
    for i, idx in enumerate(test):
        order = np.argsort(probs[i])[::-1]
        if y[idx] == order[0] and probs[i, order[1]] >= .08:
            choices.append((float(probs[i, order[1]]), i, idx, order))
    if not choices:
        raise AssertionError("没有可用于展示软答案的测试样本")
    _, i, idx, order = max(choices)
    result["example"] = {
        "dataset_index": int(idx), "label": int(y[idx]),
        "image": (digits.images[idx] / 16).round(4).tolist(),
        "classes": [int(v) for v in order[:4]],
        "probabilities": [round(float(probs[i, v] * 100), 1) for v in order[:4]],
        "distributions": {str(t): [round(float(softmax(test_logits[i:i + 1], t)[0, v] * 100), 1) for v in order[:4]]
                          for t in (1, 2, 4)},
        "other_probabilities": {str(t): round(100 - sum(float(softmax(test_logits[i:i + 1], t)[0, v] * 100) for v in order[:4]), 1)
                                for t in (1, 2, 4)},
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    assert result["accuracy"]["distilled_student"] > result["accuracy"]["hard_student"]
    assert result["teacher_parameters"] > result["student_parameters"] * 10
    (HERE / "data.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
