# Dupilcated Image Remover
# -*- coding:utf-8 -*-
# !/usr/bin/python
import argparse
import os
from PIL import Image
import numpy as np
from skimage.metrics import structural_similarity as ssim
import shutil

def load_image_as_array(image_path):
    """Load an image and convert it to a grayscale array."""
    try:
        with Image.open(image_path) as img:
            img = img.convert('L')  # Convert to grayscale for simpler comparison
            img = img.resize((100, 100))  # Resize to standard size for faster processing
            return np.array(img)
    except Exception as e:
        print(f"Error loading image {image_path}: {e}")
        return None

def calculate_similarity(img1, img2):
    """Calculate the similarity between two images using SSIM."""
    return ssim(img1, img2)

def find_duplicates(folder_path, similarity_threshold=0.9, move_to_folder=None, delete=False):
    """Find and handle duplicate images in a specified folder and its subdirectories based on visual similarity.
    Without move_to_folder or delete=True, duplicates are only listed (dry run)."""
    if not os.path.isdir(folder_path):
        print("Specified folder does not exist.")
        return

    # Store processed images for comparison
    processed_images = []
    duplicates = []

    for root, _, files in os.walk(folder_path):
        for file in files:
            file_path = os.path.join(root, file)
            
            # Only consider image files
            if file.lower().endswith(('png', 'jpg', 'jpeg', 'gif', 'bmp', 'tiff')):
                img_array = load_image_as_array(file_path)
                
                if img_array is not None:
                    is_duplicate = False
                    for original_img_path, original_img_array in processed_images:
                        similarity = calculate_similarity(original_img_array, img_array)
                        if similarity >= similarity_threshold:
                            print(f"Duplicate found: {file_path} -> {original_img_path} (Similarity: {similarity:.2f})")
                            duplicates.append(file_path)
                            if move_to_folder:
                                # Create subdirectory structure in the move folder
                                rel_path = os.path.relpath(root, folder_path)
                                target_folder = os.path.join(move_to_folder, rel_path)
                                os.makedirs(target_folder, exist_ok=True)
                                shutil.move(file_path, os.path.join(target_folder, file))
                            elif delete:
                                os.remove(file_path)

                            is_duplicate = True
                            break

                    # Only add non-duplicate images to the list
                    if not is_duplicate:
                        processed_images.append((file_path, img_array))

    if move_to_folder:
        print(f"\nMoved {len(duplicates)} duplicates to: {move_to_folder}")
    elif delete:
        print(f"\nDeleted {len(duplicates)} duplicates.")
    else:
        print(f"\nDry run: {len(duplicates)} duplicates found, nothing changed. Use --move-to DIR or --delete.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Find duplicate images (dry run by default)")
    parser.add_argument("folder", nargs="?", help="folder to clean (including subdirectories)")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--move-to", metavar="DIR", help="move duplicates to DIR")
    group.add_argument("--delete", action="store_true", help="permanently delete duplicates")
    args = parser.parse_args()

    # Folder where images are located
    folder_path = args.folder or input("Enter the path of the folder to clean (including subdirectories): ")
    if args.move_to:
        os.makedirs(args.move_to, exist_ok=True)
    find_duplicates(folder_path, move_to_folder=args.move_to, delete=args.delete)
