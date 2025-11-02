"""
Quick verification script to check project structure.
Run this without dependencies to verify files are in place.
"""

from pathlib import Path

def verify_structure():
    """Verify that all required files exist in the src/ layout."""
    base_dir = Path(__file__).parent
    
    required_files = [
        # Configuration
        "config/montage_longitudinal_double_banana.yaml",
        "config/bad_channels.yaml",
        
        # Data
        "data/s05.csv",
        
        # Source code (modern src layout)
        "src/elda/__init__.py",
        "src/elda/pipeline.py",
        "src/elda/steps/__init__.py",
        "src/elda/steps/base.py",
        "src/elda/steps/bipolar_pairing.py",
        "src/elda/steps/drop_bad_channels.py",
        "src/elda/utils/__init__.py",
        "src/elda/utils/io.py",
        
        # Entry point
        "main.py",
        
        # Tests
        "tests/__init__.py",
        "tests/test_bipolar_pairing.py",
        "tests/test_drop_bad_channels.py",
        
        # Packaging
        "setup.py",
        "pyproject.toml",
        "requirements.txt",
        
        # Documentation
        "README.md"
    ]
    
    required_dirs = [
        "config",
        "data",
        "output",
        "src",
        "src/elda",
        "src/elda/steps",
        "src/elda/utils",
        "tests"
    ]
    
    print("=" * 60)
    print("EEG Pipeline Structure Verification (src/ layout)")
    print("=" * 60)
    
    # Check directories
    print("\n📁 Checking directories...")
    all_dirs_ok = True
    for dir_name in required_dirs:
        dir_path = base_dir / dir_name
        if dir_path.exists():
            print(f"  ✓ {dir_name}/")
        else:
            print(f"  ✗ {dir_name}/ - MISSING")
            all_dirs_ok = False
    
    # Check files
    print("\n📄 Checking files...")
    all_files_ok = True
    for file_path in required_files:
        full_path = base_dir / file_path
        if full_path.exists():
            size = full_path.stat().st_size
            print(f"  ✓ {file_path} ({size:,} bytes)")
        else:
            print(f"  ✗ {file_path} - MISSING")
            all_files_ok = False
    
    # Summary
    print("\n" + "=" * 60)
    if all_dirs_ok and all_files_ok:
        print("✅ All files and directories are in place!")
        print("\n🎯 Modern src/ layout structure confirmed!")
        print("\nNext steps:")
        print("  1. Install package: pip install -e .")
        print("  2. Run tests: pytest tests/ -v")
        print("  3. Run pipeline: python main.py")
    else:
        print("❌ Some files or directories are missing!")
    print("=" * 60)

if __name__ == "__main__":
    verify_structure()

