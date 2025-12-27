#!/usr/bin/env python3
"""
setup_project.py
Setup the project structure and environment
"""
import os
import sys

def create_project_structure():
    """Create the complete project directory structure"""
    
    directories = [
        'data',
        'src',
        'notebooks',
        'config',
        'outputs',
        'outputs/logs',
        'outputs/charts',
        'report',
        'report/slides',
        'tests',
        'scripts'
    ]
    
    print("📁 Creating project structure...")
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"  Created: {directory}/")
    
    # Create empty __init__.py files
    init_files = ['src/__init__.py', 'tests/__init__.py']
    
    for init_file in init_files:
        with open(init_file, 'w') as f:
            f.write('')
        print(f"  Created: {init_file}")
    
    print("\n✅ Project structure created successfully!")
    
    # Create a sample data structure explanation
    with open('data/README.txt', 'w') as f:
        f.write("""Place your JSON data files here:
- pricing_data.json
- competitor_data.json
- historical_sales.json
- inventory_health.json
- ads_performance.json
- returns_data.json

Ensure all files are in valid JSON format.""")
    
    print("📋 Please place your JSON files in the 'data/' folder")
    print("📋 Update the configuration in 'config/settings.py' if needed")

def check_dependencies():
    """Check if required packages are installed"""
    print("\n🔍 Checking dependencies...")
    
    required_packages = [
        'pandas',
        'numpy',
        'matplotlib',
        'seaborn',
        'openpyxl'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
            print(f"  ✓ {package}")
        except ImportError:
            print(f"  ✗ {package} (missing)")
            missing_packages.append(package)
    
    if missing_packages:
        print(f"\n⚠️  Missing packages: {', '.join(missing_packages)}")
        print("Install them using: pip install " + " ".join(missing_packages))
        return False
    else:
        print("\n✅ All dependencies are satisfied!")
        return True

def main():
    """Main setup function"""
    print("="*50)
    print("KARMIC SEED PRICING ANALYSIS - PROJECT SETUP")
    print("="*50)
    
    # Create project structure
    create_project_structure()
    
    # Check dependencies
    deps_ok = check_dependencies()
    
    print("\n" + "="*50)
    print("SETUP COMPLETE!")
    print("="*50)
    
    if deps_ok:
        print("\n🎉 You're ready to start the analysis!")
        print("\nNext steps:")
        print("1. Place your JSON files in the 'data/' folder")
        print("2. Run: python scripts/run_analysis.py")
        print("3. Check the 'outputs/' folder for results")
    else:
        print("\n⚠️  Please install missing packages before proceeding")
    
    print("\n📚 Project structure created:")
    print("""
    karmic_seed_pricing_analysis/
    ├── data/           # Your JSON files go here
    ├── src/            # Python source code
    ├── notebooks/      # Jupyter notebooks
    ├── outputs/        # Generated results
    ├── report/         # Final report
    └── scripts/        # Utility scripts
    """)

if __name__ == "__main__":
    main()