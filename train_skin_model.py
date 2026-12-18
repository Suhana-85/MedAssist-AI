import os
import sys
import json
import argparse
import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, Subset, random_split
from torchvision import datasets, transforms, models

def train_skin_classifier(epochs=5, batch_size=16, learning_rate=0.001):
    # Command line argument parser
    parser = argparse.ArgumentParser(description="Train custom skin disease classifier.")
    parser.add_argument('--full', action='store_true', help='Train on the entire dataset instead of a subset.')
    parser.add_argument('--max-per-class', type=int, default=50, help='Maximum number of images per class in subset mode.')
    args = parser.parse_known_args()[0]
    
    # 1. Auto-detect Dataset Folder
    paths_to_try = [
        'datasets/archive (8)/IMG_CLASSES',
        'datasets/skin_images'
    ]
    data_dir = None
    for p in paths_to_try:
        if os.path.exists(p):
            data_dir = p
            break
            
    if not data_dir:
        raise FileNotFoundError(
            "No skin disease dataset found.\n"
            "Please make sure the Kaggle dataset folder 'datasets/archive (8)/IMG_CLASSES' exists."
        )
        
    model_dir = 'models'
    os.makedirs(model_dir, exist_ok=True)
    
    print("=" * 60)
    print("STARTING SKIN CLASSIFIER TRAINING WORKFLOW")
    print(f"Dataset directory: {data_dir}")
    print("=" * 60)
    
    # 2. Image Transformations
    train_transforms = transforms.Compose([
        transforms.Resize(256),
        transforms.CenterCrop(224),
        transforms.RandomHorizontalFlip(),
        transforms.RandomRotation(15),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
    ])
    
    val_transforms = transforms.Compose([
        transforms.Resize(256),
        transforms.CenterCrop(224),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
    ])
    
    # 3. Load full dataset
    print("Scanning dataset classes...")
    full_dataset = datasets.ImageFolder(root=data_dir)
    classes = full_dataset.classes
    num_classes = len(classes)
    
    if num_classes < 2:
        raise ValueError(
            f"Found {num_classes} classes: {classes}. At least 2 classes are required to train a classifier."
        )
        
    print(f"Discovered {num_classes} classes: {classes}")
    
    # Save the class names to JSON so the web server knows the classes
    classes_json_path = os.path.join(model_dir, 'skin_classes.json')
    with open(classes_json_path, 'w', encoding='utf-8') as f:
        json.dump(classes, f, indent=4)
    print(f"Saved class mappings to: {classes_json_path}")
    
    # 4. Handle Subset Selection for CPU training speed
    if args.full:
        print("Mode: FULL DATASET TRAINING")
        dataset_for_split = full_dataset
        total_len = len(full_dataset)
    else:
        print(f"Mode: SUBSET TESTING (Max {args.max_per_class} images per class to run quickly on CPU)")
        print("Sampling subset indices...")
        
        np.random.seed(42)
        targets = np.array(full_dataset.targets)
        subset_indices = []
        
        for class_idx in range(num_classes):
            class_indices = np.where(targets == class_idx)[0]
            count = len(class_indices)
            if count > args.max_per_class:
                sampled = np.random.choice(class_indices, args.max_per_class, replace=False)
                subset_indices.extend(sampled)
            else:
                subset_indices.extend(class_indices)
                
        # Create Subset
        dataset_for_split = Subset(full_dataset, subset_indices)
        total_len = len(subset_indices)
        print(f"Selected {total_len} total images out of {len(full_dataset)} (reduced dataset size for CPU speed).")
        
    # 5. Train/Val Split
    val_size = int(0.2 * total_len)
    # Ensure val size is at least 1 if dataset is very small
    val_size = max(val_size, 1)
    train_size = total_len - val_size
    
    train_subset, val_subset = random_split(dataset_for_split, [train_size, val_size])
    
    # Apply different transforms for train vs val subsets
    class SubsetWrapper(torch.utils.data.Dataset):
        def __init__(self, subset, transform):
            self.subset = subset
            self.transform = transform
        def __getitem__(self, index):
            x, y = self.subset[index]
            if self.transform:
                x = self.transform(x)
            return x, y
        def __len__(self):
            return len(self.subset)
            
    train_dataset = SubsetWrapper(train_subset, train_transforms)
    val_dataset = SubsetWrapper(val_subset, val_transforms)
    
    train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True, num_workers=0)
    val_loader = DataLoader(val_dataset, batch_size=batch_size, shuffle=False, num_workers=0)
    
    # 6. Initialize Pre-trained MobileNetV2
    print("Loading pre-trained MobileNetV2...")
    try:
        model = models.mobilenet_v2(weights=models.MobileNet_V2_Weights.DEFAULT)
    except Exception:
        print("Warning: Could not fetch weights online. Initializing architecture without pre-trained weights.")
        model = models.mobilenet_v2()
        
    # Freeze model features to speed up training on CPU
    for param in model.features.parameters():
        param.requires_grad = False
        
    # Replace classification head
    in_features = model.classifier[1].in_features
    model.classifier[1] = nn.Linear(in_features, num_classes)
    
    # Device configuration
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    model = model.to(device)
    print(f"Training on device: {device}")
    
    # 7. Loss and Optimizer
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.classifier[1].parameters(), lr=learning_rate)
    
    # 8. Training Loop
    print("\nStarting training loop...")
    for epoch in range(epochs):
        model.train()
        running_loss = 0.0
        correct_train = 0
        total_train = 0
        
        for images, labels in train_loader:
            images, labels = images.to(device), labels.to(device)
            
            optimizer.zero_grad()
            outputs = model(images)
            loss = criterion(outputs, labels)
            loss.backward()
            optimizer.step()
            
            running_loss += loss.item() * images.size(0)
            _, predicted = torch.max(outputs.data, 1)
            total_train += labels.size(0)
            correct_train += (predicted == labels).sum().item()
            
        epoch_loss = running_loss / train_size
        epoch_acc = (correct_train / total_train) * 100
        
        # Validation evaluation
        model.eval()
        val_loss = 0.0
        correct_val = 0
        total_val = 0
        with torch.no_grad():
            for images, labels in val_loader:
                images, labels = images.to(device), labels.to(device)
                outputs = model(images)
                loss = criterion(outputs, labels)
                
                val_loss += loss.item() * images.size(0)
                _, predicted = torch.max(outputs.data, 1)
                total_val += labels.size(0)
                correct_val += (predicted == labels).sum().item()
                
        epoch_val_loss = val_loss / val_size
        epoch_val_acc = (correct_val / total_val) * 100
        
        print(f"Epoch [{epoch+1}/{epochs}] - "
              f"Train Loss: {epoch_loss:.4f}, Train Acc: {epoch_acc:.2f}% | "
              f"Val Loss: {epoch_val_loss:.4f}, Val Acc: {epoch_val_acc:.2f}%")
              
    # 9. Save Trained Model
    model_path = os.path.join(model_dir, 'skin_model.pth')
    torch.save(model.state_dict(), model_path)
    print(f"\nModel training finished! Weights successfully saved to: {model_path}")
    print("=" * 60)

if __name__ == '__main__':
    try:
        train_skin_classifier()
    except Exception as e:
        print(f"\nTraining Failed: {e}")
