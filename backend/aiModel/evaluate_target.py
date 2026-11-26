"""Evaluate a small, hand-written Tunisian community-style probe set.

These examples are synthetic and must never be reported as real community data.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
import joblib
from sklearn.metrics import classification_report, confusion_matrix

EXAMPLES = [
    ("NEED", "Je cherche du Glucophage 850 mg à Tunis, toutes les pharmacies consultées sont en rupture."),
    ("NEED", "Aucune pharmacie à Sfax n'a mon insuline depuis trois jours."),
    ("NEED", "Où trouver du Lévothyrox à Nabeul ? Je n'en trouve plus."),
    ("NEED", "ما لقيتش الدواء متاعي في حتى صيدلية في تونس"),
    ("NEED", "نلوج على إنسولين في سوسة والصيدليات الكل قالولي مقطوع"),
    ("NEED", "famma chkoun 3andou doliprane fi sfax? mal9itouch"),
    ("NEED", "7achtni b dawa tension fi tunis, kol pharmacie tgoul ma famech"),
    ("NEED", "Le médicament est-il encore disponible à Monastir ? Je ne le trouve pas."),
    ("Available", "Glucophage 850 mg disponible ce matin à la pharmacie près de l'hôpital à Tunis."),
    ("Available", "J'ai trouvé mon insuline aujourd'hui à Sfax, stock confirmé au comptoir."),
    ("Available", "La pharmacie de Nabeul a reçu du Lévothyrox, je viens de l'acheter."),
    ("Available", "لقيت الدواء متاعي اليوم في صيدلية في تونس"),
    ("Available", "الإنسولين موجود توا في صيدلية سوسة"),
    ("Available", "l9it dawa fi pharmacie sfax lyom"),
    ("Available", "famma stock mta3 doliprane fi tunis, chrit men ghadi"),
    ("Available", "Plusieurs boîtes de ce traitement étaient disponibles à Monastir ce matin."),
    ("NR", "Combien coûte Glucophage 850 mg en Tunisie ?"),
    ("NR", "Quel dosage d'insuline dois-je prendre ?"),
    ("NR", "Je lis la notice du Lévothyrox et ses effets secondaires."),
    ("NR", "شنوة سعر الدواء هذا في تونس؟"),
    ("NR", "كيفاش نستعمل الدواء هذا؟"),
    ("NR", "9addech soum doliprane fi sfax?"),
    ("NR", "Je partage une publicité pour une pharmacie, sans information de stock."),
    ("NR", "Bonjour à tous, bonne journée de Tunis."),
]


def main():
    model = joblib.load(ROOT / "model" / "covinar_baseline.joblib")
    truth = [label for label, _ in EXAMPLES]
    prediction = model.predict([text for _, text in EXAMPLES])
    labels = ["NEED", "Available", "NR"]
    report = {"dataset": "synthetic hand-written target-domain probe", "n": len(EXAMPLES),
              "metrics": classification_report(truth, prediction, labels=labels, output_dict=True, zero_division=0),
              "confusion_matrix_labels": labels,
              "confusion_matrix": confusion_matrix(truth, prediction, labels=labels).tolist()}
    out = ROOT / "experiments" / "baseline" / "synthetic_target.json"
    out.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
