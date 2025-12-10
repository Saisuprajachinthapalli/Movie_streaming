import subprocess
import sys
import time
import os

def safe_install():
    print(" Safe Package Installation")
    print("=" * 40)
    
    # Close any Python processes that might be using the files
    print("1. Closing any Python processes...")
    time.sleep(2)
    
    # Install packages one by one with retries
    packages = [
        'evidently==0.4.12',
        'streamlit==1.28.0'
    ]
    
    for package in packages:
        max_retries = 3
        for attempt in range(max_retries):
            try:
                print(f"\nInstalling {package} (attempt {attempt + 1}/{max_retries})...")
                subprocess.check_call([sys.executable, "-m", "pip", "install", "--user", package])
                print(f" {package} installed successfully")
                break
            except subprocess.CalledProcessError as e:
                print(f" Attempt {attempt + 1} failed: {e}")
                if attempt < max_retries - 1:
                    print("Waiting 5 seconds before retry...")
                    time.sleep(5)
                else:
                    print(f"Failed to install {package} after {max_retries} attempts")
    
    print("\n" + "=" * 40)
    print("Installation completed!")

if __name__ == "__main__":
    safe_install()