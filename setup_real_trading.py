#!/usr/bin/env python3
"""
Setup script for real trading functionality
"""
import sys
import subprocess

def install_dependencies():
    """Install required dependencies"""
    print("[INFO] Installing dependencies...")
    try:
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'])
        print("[SUCCESS] Dependencies installed")
        return True
    except subprocess.CalledProcessError as e:
        print(f"[ERROR] Failed to install dependencies: {e}")
        return False

def migrate_database():
    """Run database migration"""
    print("[INFO] Running database migration...")
    try:
        subprocess.check_call([sys.executable, 'migrate_db.py'])
        print("[SUCCESS] Database migration completed")
        return True
    except subprocess.CalledProcessError as e:
        print(f"[ERROR] Database migration failed: {e}")
        return False

def create_sample_config():
    """Create sample configuration for real trading"""
    print("[INFO] Creating sample configuration...")
    sample_config = """
# Real Trading Configuration Example

## Binance Testnet Setup:
1. Create account at https://testnet.binance.vision/
2. Generate API Key and Secret
3. In trading model creation, use:
   - Trading Mode: real
   - Exchange: binance
   - API Key: your_testnet_api_key
   - API Secret: your_testnet_secret
   - Trading Enabled: true
   - Max Trade Amount: 100 (recommended for testing)

## Important Notes:
- Always start with testnet
- Use small amounts for testing
- Monitor trades closely
- Keep API keys secure
"""

    with open('REAL_TRADING_SETUP.md', 'w') as f:
        f.write(sample_config)

    print("[SUCCESS] Sample configuration created: REAL_TRADING_SETUP.md")
    return True

def main():
    """Main setup process"""
    print("=" * 60)
    print("AI Trading Game - Real Trading Setup")
    print("=" * 60)

    # Install dependencies
    if not install_dependencies():
        print("[ERROR] Setup failed at dependency installation")
        sys.exit(1)

    # Migrate database
    if not migrate_database():
        print("[ERROR] Setup failed at database migration")
        sys.exit(1)

    # Create sample configuration
    if not create_sample_config():
        print("[ERROR] Setup failed at configuration creation")
        sys.exit(1)

    print("\n" + "=" * 60)
    print("Setup completed successfully!")
    print("=" * 60)
    print("\nNext steps:")
    print("1. Read REAL_TRADING_SETUP.md for configuration instructions")
    print("2. Start the application: python app.py")
    print("3. Add a new trading model with real trading configuration")
    print("4. Test with small amounts on testnet first")

if __name__ == '__main__':
    main()