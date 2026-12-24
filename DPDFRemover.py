# Dupilcated PDF Remover
# -*- coding:utf-8 -*-
# !/usr/bin/python
import argparse
import os
import hashlib
import imagehash
from PIL import Image
from PyPDF2 import PdfReader

def get_image_hash(image_path):
    """Generate a perceptual hash for an image file."""
    with Image.open(image_path) as img:
        img_hash = imagehash.average_hash(img)
    return img_hash

def get_pdf_hash(pdf_path):
    """Generate a hash for a PDF file based on its content."""
    hasher = hashlib.md5()
    has_text = False
    try:
        with open(pdf_path, 'rb') as f:
            pdf = PdfReader(f)
            for page in pdf.pages:
                text = page.extract_text()
                has_text = has_text or bool(text.strip())
                hasher.update(text.encode('utf-8', errors='ignore'))
    except Exception as e:
        print(f"Error processing PDF {pdf_path}: {e}")
        return None
    # Scanned PDFs without text would all share the same hash, so never treat them as duplicates
    return hasher.hexdigest() if has_text else None

def find_duplicate_files(folder_path):
    """Find duplicate images and PDFs in a folder, including subdirectories."""
    file_hashes = {}
    duplicates = []

    # Traverse through all files in the folder and subdirectories
    for root, _, files in os.walk(folder_path):
        for file in files:
            file_path = os.path.join(root, file)
            try:
                # Process image files
                if file.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp')):
                    img_hash = get_image_hash(file_path)

                    if img_hash in file_hashes:
                        print(f"Duplicate found: {file_path} -> {file_hashes[img_hash]}")
                        duplicates.append(file_path)
                    else:
                        file_hashes[img_hash] = file_path

                # Process PDF files
                elif file.lower().endswith('.pdf'):
                    pdf_hash = get_pdf_hash(file_path)

                    if pdf_hash is None:
                        print(f"Skipped (no comparable text): {file_path}")
                    elif pdf_hash in file_hashes:
                        print(f"Duplicate found: {file_path} -> {file_hashes[pdf_hash]}")
                        duplicates.append(file_path)
                    else:
                        file_hashes[pdf_hash] = file_path
            except Exception as e:
                print(f"Error processing {file_path}: {e}")

    return duplicates

def delete_files(file_list):
    """Delete files from the given list."""
    for file in file_list:
        try:
            os.remove(file)
            print(f"Deleted: {file}")
        except Exception as e:
            print(f"Error deleting {file}: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Find duplicate images and PDFs (dry run by default)")
    parser.add_argument("folder", nargs="?", help="folder to clean (including subdirectories)")
    parser.add_argument("--delete", action="store_true", help="permanently delete duplicates")
    args = parser.parse_args()

    print("검증되지 않은 스크립트이므로 --delete 사용 전 반드시 결과 목록을 확인하고 백업할 것")
    folder_path = args.folder or input("Enter the folder path to clean duplicate images and PDFs: ")

    if os.path.exists(folder_path):
        duplicates = find_duplicate_files(folder_path)

        if not duplicates:
            print("No duplicate files found.")
        elif args.delete:
            print(f"Found {len(duplicates)} duplicate files.")
            delete_files(duplicates)
        else:
            print(f"Dry run: {len(duplicates)} duplicate files found, nothing deleted. Use --delete to delete them.")
    else:
        print("Invalid folder path!")
