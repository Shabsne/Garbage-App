import random, shutil
from pathlib import Path
import kagglehub

sti = Path(kagglehub.dataset_download("mostafaabla/garbage-classification"))
print("Datasæt ligger her:", sti)
kilde = sti / "garbage_classification"
maal = Path("affald")

random.seed(42)
for klasse in sorted(kilde.iterdir()):
    billeder = list(klasse.glob("*"))
    random.shuffle(billeder)
    n = len(billeder)
    print(f"{klasse.name:15} {n} billeder")
    dele = {
        "train": billeder[: int(n * 0.8)],
        "val": billeder[int(n * 0.8) : int(n * 0.9)],
        "test": billeder[int(n * 0.9) :],
    }
    for del_navn, filer in dele.items():
        mappe = maal / del_navn / klasse.name
        mappe.mkdir(parents=True, exist_ok=True)
        for f in filer:
            shutil.copy(f, mappe / f.name)
            