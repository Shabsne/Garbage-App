import torch
from torch import nn
from torchvision import datasets, models, transforms
from torch.utils.data import DataLoader

enhed = "mps" if torch.backends.mps.is_available() else "cpu"

normaliser = transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
traen_tf = transforms.Compose([
    transforms.RandomResizedCrop(224),
    transforms.RandomHorizontalFlip(),
    transforms.ColorJitter(0.3, 0.3, 0.3),
    transforms.ToTensor(),
    normaliser,
])
test_tf = transforms.Compose([
    transforms.Resize(256),
    transforms.CenterCrop(224),
    transforms.ToTensor(),
    normaliser,
])

traen = datasets.ImageFolder("affald/train", traen_tf)
val = datasets.ImageFolder("affald/val", test_tf)
test = datasets.ImageFolder("affald/test", test_tf)

traen_dl = DataLoader(traen, batch_size=32, shuffle=True)
val_dl = DataLoader(val, batch_size=64)
test_dl = DataLoader(test, batch_size=64)

model = models.resnet18(weights=models.ResNet18_Weights.DEFAULT)
model.fc = nn.Linear(model.fc.in_features, len(traen.classes))
model = model.to(enhed)

tab = nn.CrossEntropyLoss()
optimizer = torch.optim.AdamW(model.parameters(), lr=1e-4)


def accuracy(dl):
    model.eval()
    rigtige = 0
    with torch.no_grad():
        for x, y in dl:
            x, y = x.to(enhed), y.to(enhed)
            rigtige += (model(x).argmax(1) == y).sum().item()
    return rigtige / len(dl.dataset)


bedste = 0
for epoch in range(8):
    model.train()
    for x, y in traen_dl:
        x, y = x.to(enhed), y.to(enhed)
        optimizer.zero_grad()
        loss = tab(model(x), y)
        loss.backward()
        optimizer.step()
    val_acc = accuracy(val_dl)
    print(f"epoch {epoch + 1}: loss {loss.item():.3f}  val {val_acc:.3f}")
    if val_acc > bedste:
        bedste = val_acc
        torch.save(model.state_dict(), "resnet_best.pt")

model.load_state_dict(torch.load("resnet_best.pt"))
print(f"test accuracy: {accuracy(test_dl):.3f}")
