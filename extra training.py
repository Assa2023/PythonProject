import torch
import torch.nn as nn
import torch.optim as optim
from torchvision import datasets, transforms, models
from torchvision.models import resnet50, ResNet50_Weights
from torch.utils.data import DataLoader
from tqdm import tqdm
import os
from sklearn.metrics import classification_report, accuracy_score

# Define the output base folder from the data processing script
processed_data_path = r"C:\Users\HP\Desktop\processed_data_split"
train_dir = os.path.join(processed_data_path, "train")
test_dir = os.path.join(processed_data_path, "test")

# Image transforms (same as processing script, but ensure consistency)
transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406],
                         [0.229, 0.224, 0.225])
])

# Load datasets with optimized DataLoader settings
num_workers = 4  # Adjust based on your CPU cores
pin_memory = True if torch.cuda.is_available() else False
train_loader = DataLoader(train_data, batch_size=32, shuffle=True, num_workers=num_workers, pin_memory=pin_memory)
test_loader = DataLoader(test_data, batch_size=32, num_workers=num_workers, pin_memory=pin_memory)

# Device
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# Load ResNet50 with pre-trained weights
model = resnet50(weights=ResNet50_Weights.DEFAULT)
num_ftrs = model.fc.in_features
model.fc = nn.Linear(num_ftrs, len(train_data.classes))
model = model.to(device)

# Loss and optimizer
criterion = nn.CrossEntropyLoss()
optimizer = optim.Adam(model.parameters(), lr=0.0001)

# Training loop with progress bar and evaluation
epochs = 5
class_names = train_data.classes  # Get class names from the dataset

for epoch in range(epochs):
    model.train()
    train_loss = 0
    train_correct = 0
    train_total = 0

    train_progress_bar = tqdm(train_loader, desc=f"Epoch {epoch+1}/{epochs} (Train)")

    for images, labels in train_progress_bar:
        images, labels = images.to(device), labels.to(device)
        outputs = model(images)

        loss = criterion(outputs, labels)
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()

        train_loss += loss.item()
        _, predicted = torch.max(outputs, 1)
        train_correct += (predicted == labels).sum().item()
        train_total += labels.size(0)

        train_progress_bar.set_postfix(loss=f"{loss.item():.4f}", acc=f"{100 * train_correct / train_total:.2f}%")

    train_accuracy = 100 * train_correct / train_total
    print(f"Epoch {epoch+1}/{epochs} - Train Loss: {train_loss:.4f} - Train Accuracy: {train_accuracy:.2f}%")

    # Evaluation on the test set
    model.eval()
    all_preds = []
    all_labels = []
    test_loss = 0
    test_correct = 0
    test_total = 0

    with torch.no_grad():
        test_progress_bar = tqdm(test_loader, desc=f"Epoch {epoch+1}/{epochs} (Test)")
        for images, labels in test_progress_bar:
            images, labels = images.to(device), labels.to(device)
            outputs = model(images)
            loss = criterion(outputs, labels)

            test_loss += loss.item()
            _, predicted = torch.max(outputs, 1)
            test_correct += (predicted == labels).sum().item()
            test_total += labels.size(0)

            all_preds.extend(predicted.cpu().numpy())
            all_labels.extend(labels.cpu().numpy())

            test_progress_bar.set_postfix(loss=f"{loss.item():.4f}", acc=f"{100 * test_correct / test_total:.2f}%")

    test_accuracy = accuracy_score(all_labels, all_preds)
    report = classification_report(all_labels, all_preds, target_names=class_names, zero_division=0)

    print(f"Epoch {epoch+1}/{epochs} - Test Loss: {test_loss:.4f} - Test Accuracy: {test_accuracy:.2f}%")
    print("Classification Report (Test Set):\n", report)

    if "Metal" in class_names and "Organic" in class_names:
        metal_index = class_names.index("Metal")
        organic_index = class_names.index("Organic")

        metal_metrics = report.split('\n')[metal_index + 2].split()
        organic_metrics = report.split('\n')[organic_index + 2].split()

        print(f"\n--- Metrics for 'Metal' ---")
        print(f"Precision: {metal_metrics[1]}")
        print(f"Recall:    {metal_metrics[2]}")
        print(f"F1-score:  {metal_metrics[3]}")

        print(f"\n--- Metrics for 'Organic' ---")
        print(f"Precision: {organic_metrics[1]}")
        print(f"Recall:    {organic_metrics[2]}")
        print(f"F1-score:  {organic_metrics[3]}")
    elif "Metal" in class_names:
        metal_index = class_names.index("Metal")
        metal_metrics = report.split('\n')[metal_index + 2].split()
        print(f"\n--- Metrics for 'Metal' ---")
        print(f"Precision: {metal_metrics[1]}")
        print(f"Recall:    {metal_metrics[2]}")
        print(f"F1-score:  {metal_metrics[3]}")
    elif "Organic" in class_names:
        organic_index = class_names.index("Organic")
        organic_metrics = report.split('\n')[organic_index + 2].split()
        print(f"\n--- Metrics for 'Organic' ---")
        print(f"Precision: {organic_metrics[1]}")
        print(f"Recall:    {organic_metrics[2]}")
        print(f"F1-score:  {organic_metrics[3]}")
    else:
        print("\nWarning: 'Metal' or 'Organic' class not found in class names.")

# Save model
torch.save(model.state_dict(), "resnet50_trained.pth")
print("✅ Model saved as 'resnet50_trained.pth'")