import argparse
import logging
import numpy as np
import pandas as pd
from pathlib import Path

import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import Dataset, DataLoader
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import RobustScaler
from sklearn.metrics import f1_score, roc_auc_score

logging.basicConfig(level=logging.INFO)
log = logging.getLogger(__name__)

CHARSET = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.-_~:/?#[]@!$&'()*+,;=%"
CHAR2IDX = {c: i + 2 for i, c in enumerate(CHARSET)}
VOCAB_SIZE = len(CHAR2IDX) + 2
MAX_URL_LEN = 200

FEATURE_COLS = [
    "url_length","domain_length","path_length","count_at","count_hyphen","count_dot",
    "count_double_slash","count_percent","count_question","count_ampersand","is_https",
    "has_ip_address","subdomain_count","path_depth","has_port","query_length",
    "suspicious_tld","legitimate_tld","digit_count_in_domain","digit_letter_ratio",
    "tld_length","suspicious_keyword_count","domain_entropy","alpha_ratio",
    "max_token_length","is_random_domain","is_known_brand","brand_impersonation",
    "subdomain_has_brand",
]

def url_to_tensor(url):
    idx = [CHAR2IDX.get(c, 1) for c in str(url)[:MAX_URL_LEN]]
    idx += [0] * (MAX_URL_LEN - len(idx))
    return torch.tensor(idx, dtype=torch.long)

class PhishingDataset(Dataset):
    def __init__(self, df, scaler=None, fit=False):
        self.urls = df["url"].tolist()
        self.labels = torch.tensor(df["label"].values, dtype=torch.float32)

        feats = df[FEATURE_COLS].fillna(0).values.astype(np.float32)
        if fit:
            self.scaler = RobustScaler()
            feats = self.scaler.fit_transform(feats)
        else:
            self.scaler = scaler
            feats = scaler.transform(feats)

        feats = np.clip(feats, -10, 10)
        self.feats = torch.tensor(feats, dtype=torch.float32)

    def __len__(self): return len(self.urls)

    def __getitem__(self, i):
        return {
            "chars": url_to_tensor(self.urls[i]),
            "feats": self.feats[i],
            "label": self.labels[i],
        }

class PhishingModel(nn.Module):
    def __init__(self, dropout=0.5):
        super().__init__()
        self.emb = nn.Embedding(VOCAB_SIZE, 64, padding_idx=0)
        self.conv1 = nn.Conv1d(64, 64, 3, padding=1)
        self.conv2 = nn.Conv1d(64, 32, 3, padding=1)
        self.pool = nn.MaxPool1d(2)
        self.lstm = nn.LSTM(32, 32, batch_first=True, bidirectional=True)

        self.f1 = nn.Linear(len(FEATURE_COLS), 32)
        self.f2 = nn.Linear(32, 16)

        self.m1 = nn.Linear(64 + 16, 64)
        self.m2 = nn.Linear(64, 32)
        self.out = nn.Linear(32, 1)

        self.d = nn.Dropout(dropout)

    def forward(self, chars, feats):
        x = self.emb(chars).permute(0,2,1)
        x = self.pool(F.relu(self.conv1(x)))
        x = self.pool(F.relu(self.conv2(x)))
        x = x.permute(0,2,1)

        _, (h, _) = self.lstm(x)
        x = torch.cat([h[-2], h[-1]], dim=1)

        f = F.relu(self.f1(feats))
        f = self.d(f)
        f = F.relu(self.f2(f))

        x = torch.cat([x, f], dim=1)
        x = self.d(F.relu(self.m1(x)))
        x = self.d(F.relu(self.m2(x)))
        return self.out(x)

class Trainer:
    def __init__(self, model, device, lr=1e-3):
        self.m = model.to(device)
        self.d = device
        self.opt = torch.optim.Adam(model.parameters(), lr=lr)
        self.crit = nn.BCEWithLogitsLoss()

    def step(self, b):
        x = b["chars"].to(self.d)
        f = b["feats"].to(self.d)
        y = b["label"].to(self.d)

        logit = self.m(x, f).squeeze(1)
        loss = self.crit(logit, y)
        prob = torch.sigmoid(logit)
        return loss, prob, y

    def train_epoch(self, dl):
        self.m.train()
        total = 0
        for b in dl:
            self.opt.zero_grad()
            loss, _, _ = self.step(b)
            loss.backward()
            self.opt.step()
            total += loss.item()
        return total / len(dl)

    @torch.no_grad()
    def eval(self, dl):
        self.m.eval()
        probs, labels = [], []
        for b in dl:
            _, p, y = self.step(b)
            probs.extend(p.cpu().numpy())
            labels.extend(y.cpu().numpy())

        probs = np.array(probs)
        labels = np.array(labels)
        preds = (probs >= 0.5).astype(int)

        return {
            "f1": f1_score(labels, preds),
            "auc": roc_auc_score(labels, probs),
        }

class PhishingPredictor:
    def __init__(self, ckpt, scaler, device="cpu"):
        self.d = torch.device(device)
        self.scaler = scaler
        self.m = PhishingModel()
        self.m.load_state_dict(torch.load(ckpt, map_location=self.d)["model_state"])
        self.m.to(self.d).eval()

    @torch.no_grad()
    def predict(self, urls):
        from url_feature_extractor import URLFeatureExtractor
        df = URLFeatureExtractor().extract_batch(urls)

        feats = df[FEATURE_COLS].fillna(0).values.astype(np.float32)
        feats = self.scaler.transform(feats)
        feats = np.clip(feats, -10, 10)

        ft = torch.tensor(feats, dtype=torch.float32).to(self.d)
        ct = torch.stack([url_to_tensor(u) for u in urls]).to(self.d)

        probs = torch.sigmoid(self.m(ct, ft).squeeze(1)).cpu().numpy()

        return [{"url": u, "prob": float(p)} for u, p in zip(urls, probs)]

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--features")
    p.add_argument("--epochs", type=int, default=10)
    p.add_argument("--batch", type=int, default=128)
    p.add_argument("--predict", nargs="+")
    p.add_argument("--checkpoint")
    args = p.parse_args()

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    if args.predict:
        df = pd.read_csv(args.features)
        scaler = RobustScaler().fit(df[FEATURE_COLS])
        pred = PhishingPredictor(args.checkpoint, scaler, device)
        print(pred.predict(args.predict))
        return

    df = pd.read_csv(args.features)
    tr, te = train_test_split(df, test_size=0.2, stratify=df["label"], random_state=42)

    train = PhishingDataset(tr, fit=True)
    test  = PhishingDataset(te, scaler=train.scaler)

    dl_tr = DataLoader(train, batch_size=args.batch, shuffle=True)
    dl_te = DataLoader(test, batch_size=args.batch)

    model = PhishingModel()
    trainer = Trainer(model, device)

    for e in range(args.epochs):
        loss = trainer.train_epoch(dl_tr)
        metrics = trainer.eval(dl_te)
        log.info(f"{e+1} loss={loss:.4f} f1={metrics['f1']:.4f} auc={metrics['auc']:.4f}")

    Path("model").mkdir(exist_ok=True)
    torch.save({"model_state": model.state_dict()}, "model/best_model.pt")

if __name__ == "__main__":
    main()