import sys, pandas as pd

def load_truth(path):
    df = pd.read_csv(path, dtype=str).fillna('')
    df.columns = ['a', 'b']
    sample_a = set(df['a'])                       # ALL A ids, including negatives
    pos = df[(df['a'] != '') & (df['b'] != '')]
    truth = set(zip(pos['a'], pos['b']))
    return truth, sample_a

def load_pred(path):
    df = pd.read_csv(path, dtype=str, header=None, names=['a', 'b']).fillna('')
    df = df[(df['a'] != '') & (df['b'] != '')]
    return set(zip(df['a'], df['b']))

def main(truth_path, pred_path):
    truth_pairs, sample_a = load_truth(truth_path)
    pred_pairs = load_pred(pred_path)
    pred_sample = {(a, b) for a, b in pred_pairs if a in sample_a}

    tp = len(pred_sample & truth_pairs)
    fp = len(pred_sample - truth_pairs)
    fn = len(truth_pairs - pred_sample)
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * p * r / (p + r) if p + r else 0.0
    print(f"sample A rows (all):      {len(sample_a)}")
    print(f"truth pairs (non-empty):  {len(truth_pairs)}")
    print(f"pred pairs on sample:     {len(pred_sample)}")
    print(f"TP={tp}  FP={fp}  FN={fn}")
    print(f"Precision={p:.4f}  Recall={r:.4f}  F1={f1:.4f}")

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])