from torchvision import datasets

train_data = datasets.ImageFolder(train_dir)
print(f"Number of classes: {len(train_data.classes)}")
print(f"Image count: {len(train_data.samples)}")

# List first few samples
for i in range(min(5, len(train_data.samples))):
    print(train_data.samples[i])
