import os
from PIL import Image
from tqdm import tqdm
import random
import shutil

input_folder = r"C:\Users\HP\Desktop\data"
output_base_folder = r"C:\Users\HP\Desktop\processed_data_split1"
target_size = (224, 224)
train_ratio = 0.8
test_ratio = 0.2

os.makedirs(os.path.join(output_base_folder, "train"), exist_ok=True)
os.makedirs(os.path.join(output_base_folder, "test"), exist_ok=True)

for category in os.listdir(input_folder):
    category_path = os.path.join(input_folder, category)
    if os.path.isdir(category_path):
        image_files = [f for f in os.listdir(category_path) if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
        random.shuffle(image_files)

        train_split = int(len(image_files) * train_ratio)
        train_images = image_files[:train_split]
        test_images = image_files[train_split:]

        train_output_folder = os.path.join(output_base_folder, "train", category)
        os.makedirs(train_output_folder, exist_ok=True)
        for filename in tqdm(train_images, desc=f"Resizing Train ({category})"):
            img_path = os.path.join(category_path, filename)
            try:
                img = Image.open(img_path).convert('RGB')
                img = img.resize(target_size)
                img.save(os.path.join(train_output_folder, filename))
            except Exception as e:
                print(f"Error resizing train image {img_path}: {e}")

        test_output_folder = os.path.join(output_base_folder, "test", category)
        os.makedirs(test_output_folder, exist_ok=True)
        for filename in tqdm(test_images, desc=f"Resizing Test ({category})"):
            img_path = os.path.join(category_path, filename)
            try:
                img = Image.open(img_path).convert('RGB')
                img = img.resize(target_size)
                img.save(os.path.join(test_output_folder, filename))
            except Exception as e:
                print(f"Error resizing test image {img_path}: {e}")

print(f"✅ All images resized and split into train/test (80%/20%) in '{output_base_folder}'.")