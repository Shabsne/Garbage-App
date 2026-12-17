import torch
from torch import nn
from torchvision import datasets, models, transforms
from torch.utils.data import DataLoader

tf = transforms.Compose([
    transforms.Resize(256),
    transforms.CenterCrop(224),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
])

test = datasets.ImageFolder("affald/test", tf)

model = models.resnet18()
model.fc = nn.Linear(model.fc.in_features, len(test.classes))
model.load_state_dict(torch.load("resnet_best.pt", map_location="cpu"))
model.eval()

rigtige = 0
with torch.no_grad():
    for x, y in DataLoader(test, batch_size=64):
        rigtige += (model(x).argmax(1) == y).sum().item()

print(f"test accuracy: {rigtige / len(test):.3f} ({rigtige} af {len(test)} rigtige)")
