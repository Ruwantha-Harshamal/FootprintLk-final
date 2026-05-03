"""
run_user.py

Start User Application
Access at: http://localhost:5000
"""

import subprocess
import sys
import os

if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description='Start User Application')
    parser.add_argument('--port', type=int, default=5000, help='Port to run the server on')
    args = parser.parse_args()

    print("\n" + "=" * 70)
    print("STARTING USER APPLICATION")
    print("=" * 70)
    print(f"Access at: http://localhost:{args.port}")
    print("=" * 70 + "\n")
    
    # Change to User/backend directory
    os.chdir(os.path.join(os.path.dirname(__file__), 'User', 'backend'))
    
    subprocess.run([sys.executable, 'app.py', '--port', str(args.port)])
