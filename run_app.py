"""
Simple launcher for the Bitcoin Transaction Flow Mapper
"""

import subprocess
import sys
import os

def main():
    """Launch the Streamlit application"""
    print("🚀 Starting Bitcoin Transaction Flow Mapper...")
    print("=" * 50)
    
    # Check if we're in the right directory
    required_files = ['app.py', 'config.py', 'bitcoin_api.py', 'requirements.txt']
    missing_files = [f for f in required_files if not os.path.exists(f)]
    
    if missing_files:
        print(f"❌ Missing required files: {', '.join(missing_files)}")
        print("Please make sure you're running this from the correct directory.")
        return False
    
    # Try to run the Streamlit app
    try:
        print("📱 Opening Streamlit application...")
        print("🌐 The app will open in your default browser")
        print("🔗 If it doesn't open automatically, go to: http://localhost:8501")
        print("⏹️  To stop the app, press Ctrl+C in this terminal")
        print("=" * 50)
        
        # Run streamlit
        subprocess.run([sys.executable, "-m", "streamlit", "run", "app.py"], check=True)
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to start Streamlit: {e}")
        print("💡 Try installing dependencies first: pip install -r requirements.txt")
        return False
    except KeyboardInterrupt:
        print("\n👋 Application stopped by user")
        return True
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

if __name__ == "__main__":
    success = main()
    if not success:
        input("Press Enter to exit...")
    sys.exit(0 if success else 1)